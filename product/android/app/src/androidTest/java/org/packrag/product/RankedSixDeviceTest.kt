package org.packrag.product

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import java.util.UUID
import java.util.zip.ZipFile
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.packrag.crypto.RawManifestVerifier as Crypto
import org.packrag.generator.GenerationPolicy
import org.packrag.generator.GenerationRequest
import org.packrag.generator.GeneratorTokenizer
import org.packrag.generator.LlamaGenerator
import org.packrag.model.Query
import org.packrag.packs.PackRegistry
import org.packrag.packs.PackVerifier
import org.packrag.retrieval.Retrieval
import org.packrag.runtime.Prompt
import org.packrag.runtime.OutputValidator

/** Runs real Android SQLite/FTS and native GGUF tokenization against frozen host outputs.
 * Retrieval uses frozen real host encoder vectors; it does not claim fresh phone encoder parity. */
@RunWith(AndroidJUnit4::class)
class RankedSixDeviceTest {
    private val instrumentation get()=InstrumentationRegistry.getInstrumentation()
    private val context get()=instrumentation.targetContext
    private fun policy()=GenerationPolicy.rankedSix(context.assets.open("generation-profile-ranked-six-v1.json").use{it.readBytes()})
    private fun generator(vocabularyOnly:Boolean)=LlamaGenerator(File(context.filesDir,"models/LFM2.5-2.6B-QAD-Q4_0.gguf"),
        File(context.filesDir,"models/chat_template.jinja"),vocabularyOnly=vocabularyOnly,generationPolicy=policy())
    private fun strings(row:JSONObject,key:String)=row.getJSONArray(key).let{a->(0 until a.length()).map{a.getString(it)}}
    private fun promptText(system:String,user:String)="<|startoftext|><|im_start|>system\n$system<|im_end|>\n<|im_start|>user\n$user<|im_end|>\n<|im_start|>assistant\n<think>"
    private fun hash(bytes:ByteArray)=java.security.MessageDigest.getInstance("SHA-256").digest(bytes).joinToString(""){"%02x".format(it.toInt() and 255)}

    @Test fun retrievalAndPromptParityFor142FrozenHostCases() {
        val assets=instrumentation.context.assets
        val reference=JSONObject(assets.open("ranked-six-v1/reference.json").bufferedReader().use{it.readText()})
        val root=File(context.filesDir,"ranked-six-${UUID.randomUUID()}");assertTrue(root.mkdir())
        val audit=JSONArray();val errors=mutableListOf<String>()
        try {
            generator(true).use { native ->
                val installedHash=ZipFile(context.applicationInfo.sourceDir).use{zip->
                    zip.getInputStream(zip.getEntry("lib/${native.nativeAbi}/libpackrag_jni.so")).use{hash(it.readBytes())}
                }
                assertEquals(native.identity.runtimeBinarySha256,installedHash)
                var rendered=""
                val tokenizer=object:GeneratorTokenizer {
                    override fun tokenize(text:String,addSpecial:Boolean)=native.tokenize(text,addSpecial)
                    override fun renderTokens(system:String,user:String):IntArray {
                        rendered=promptText(system,user);return native.renderTokens(system,user)
                    }
                }
                val profile=JSONObject(context.assets.open("toolchain.lock.json").bufferedReader().use{it.readText()}).getJSONObject("embedder").getJSONObject("pack_profile")
                val schema=context.assets.open("schema.sql").bufferedReader().use{it.readText()}
                val packs=reference.getJSONArray("packs");val cases=reference.getJSONArray("cases")
                assertEquals(142,cases.length())
                for(p in 0 until packs.length()) {
                    val pack=packs.getJSONObject(p);val name=pack.getString("name")
                    val keys=if(pack.getBoolean("signed")) listOf(assets.open("ranked-six-v1/$name.raw").use{it.readBytes()}) else emptyList()
                    val transport=File(root,"$name.kpack")
                    assets.open("ranked-six-v1/$name.kpack").use{input->transport.outputStream().use{input.copyTo(it)}}
                    assertEquals(pack.getString("sha256"),Crypto.fileHash(transport))
                    PackRegistry(File(root,"registry-$name"),PackVerifier(keys,profile,schema,true,allowUnsignedDevelopment=true)).use { registry ->
                        registry.activate(transport)
                        for(c in 0 until cases.length()) {
                            val case=cases.getJSONObject(c);if(case.getString("pack")!=name) continue
                            val record=JSONObject().put("id",case.getString("id")).put("pack",name)
                            try {
                                val values=case.getJSONArray("query_vector");val vector=FloatArray(values.length()){values.getDouble(it).toFloat()}
                                val query=Query(case.getString("question"),reference.getString("as_of"))
                                val result=Retrieval.retrieve(registry.snapshot(),query,vector,candidateWise=true)
                                assertFalse(result.ambiguous)
                                val ids=result.candidates.map{it.chunk.id}
                                record.put("shortlist",JSONArray(ids));assertEquals("shortlist",strings(case,"shortlist"),ids)
                                val expectedFlags=case.getJSONArray("admitted")
                                assertEquals((0 until expectedFlags.length()).map{expectedFlags.getBoolean(it)},result.candidates.map{it.relevant})
                                val prepared=Prompt.prepare(query,registry.snapshot(),result.candidates,tokenizer,policy(),allowUncalibratedContext=true)
                                record.put("selected",JSONArray(prepared.evidence.map{it.chunk.id})).put("prefill",prepared.tokens.size)
                                    .put("prompt_sha256",hash(rendered.toByteArray())).put("maximum",prepared.maximum)
                                assertEquals("selected",strings(case,"selected"),prepared.evidence.map{it.chunk.id})
                                assertEquals("native prompt tokens",case.getInt("prompt_tokens"),prepared.tokens.size)
                                assertEquals("rendered prompt hash",case.getString("prompt_sha256"),hash(rendered.toByteArray()))
                                assertEquals(case.getInt("output_cap"),prepared.maximum)
                                assertEquals(6144,prepared.context.profile.context);assertEquals(6,prepared.context.profile.chunks)
                                assertEquals(prepared.maximum-1024,prepared.generationRequest().reasoningBudget)
                                record.put("status","PASS")
                            } catch(failure:Throwable) {
                                val message="${case.getString("id")}: ${failure.javaClass.simpleName}: ${failure.message}"
                                errors.add(message);record.put("status","FAIL").put("error",message)
                            }
                            audit.put(record)
                        }
                    }
                }
            }
        } finally {
            File(context.filesDir,"ranked-six-parity-result.json").writeText(JSONObject().put("status",if(errors.isEmpty() && audit.length()==142) "PASS" else "FAIL")
                .put("actual_android_sqlite",true).put("actual_native_tokenizer",true).put("host_encoder_vectors",true)
                .put("generated_answers",0).put("cases",audit).put("errors",JSONArray(errors)).toString(2))
            root.deleteRecursively()
        }
        assertEquals(errors.joinToString("\n"),emptyList<String>(),errors)
    }

    /** Explicitly small sampler smoke, separate from answer-quality and performance evaluations. */
    @Test fun boundedNative6144Generation() {
        generator(false).use { native ->
            val user="Question:\nWhat must I do before removing the panel?\n\nEvidence:\n[S1] Test repair guide — prerequisite\nDisconnect the power before removing the panel."
            val tokens=native.renderTokens(policy().system(""),user)
            val emission=native.generate(GenerationRequest(policy(),tokens,1025,listOf("Disconnect the power before removing the panel."))){false}
            try {
                val closing=native.tokenize("</think>").single();val partition=emission.emitted.indexOf(closing)+1
                assertTrue("Reasoning sampler must close its partition",partition>0)
                assertTrue(emission.emitted.size<=1025)
                val output=OutputValidator.validate(emission.buffer.toString(Charsets.UTF_8),setOf("S1"),emission.stop==1)
                val result=JSONObject().put("context",6144).put("maximum",1025).put("reasoning_budget",1)
                    .put("reasoning_tokens",partition).put("emitted_tokens",emission.emitted.size).put("stop",emission.stop)
                    .put("answer_state",output.state).put("answer",output.text).put("prefill_ms",emission.prefillMs)
                    .put("decode_ms",emission.decodeWallMs).put("status",if(output.state=="ANSWER_ACCEPTED") "PASS" else "FAIL")
                File(context.filesDir,"ranked-six-native-smoke.json").writeText(result.toString(2))
                assertEquals("ANSWER_ACCEPTED",output.state)
            } finally { emission.buffer.fill(0) }
        }
    }
}
