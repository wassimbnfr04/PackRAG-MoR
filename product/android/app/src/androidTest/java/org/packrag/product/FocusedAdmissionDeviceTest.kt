package org.packrag.product

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import java.util.UUID
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.packrag.crypto.RawManifestVerifier as Crypto
import org.packrag.packs.*
import org.packrag.retrieval.Retrieval
import org.packrag.runtime.Prompt
import org.packrag.runtime.AdmissionFailure
import org.packrag.generator.GeneratorTokenizer
import org.packrag.model.Query

/** Actual SQLite/embedding-vector/selection parity. Token counting is a test double. */
@RunWith(AndroidJUnit4::class)
class FocusedAdmissionDeviceTest {
    @Test fun unrelatedPackDoesNotBlockAdmittedEvidence() {
        val instrument=InstrumentationRegistry.getInstrumentation();val context=instrument.targetContext
        val assets=instrument.context.assets
        val reference=assets.open("admission-v2/reference.json").bufferedReader().use { JSONObject(it.readText()) }
        val root=File(context.filesDir,"focused-admission-${UUID.randomUUID()}");assertTrue(root.mkdir())
        try {
            val profile=context.assets.open("toolchain.lock.json").bufferedReader().use { JSONObject(it.readText()).getJSONObject("embedder").getJSONObject("pack_profile") }
            val schema=context.assets.open("schema.sql").bufferedReader().use { it.readText() }
            val keys=(0..1).map { assets.open("admission-v2/key-$it.raw").use { stream->stream.readBytes() } }
            PackRegistry(File(root,"registry"),PackVerifier(keys,profile,schema,true)).use { registry->
                for(index in 0..1) {
                    val file=File(root,"pack-$index.kpack")
                    assets.open("admission-v2/pack-$index.kpack").use { input->file.outputStream().use { input.copyTo(it) } }
                    assertEquals(reference.getJSONArray("packs").getJSONObject(index).getString("sha256"),Crypto.fileHash(file))
                    registry.activate(file)
                }
                val query=Query(reference.getString("question"),reference.getString("as_of"))
                val values=reference.getJSONArray("query_vector");val vector=FloatArray(values.length()) { values.getDouble(it).toFloat() }
                val tokenizer=object:GeneratorTokenizer {
                    override fun tokenize(text:String,addSpecial:Boolean)=IntArray(text.split(Regex("\\s+")).size) { it }
                    override fun renderTokens(system:String,user:String)=tokenize(system+user)
                }
                val packs=registry.snapshot()
                val legacy=Retrieval.retrieve(packs,query,vector)
                val failure=assertThrows(AdmissionFailure::class.java) { Prompt.prepare(query,packs,legacy.candidates,tokenizer) }
                assertEquals(reference.getString("expected_legacy_mixed_state"),failure.state)
                val improved=Retrieval.retrieve(packs,query,vector,candidateWise=true)
                assertFalse(improved.ambiguous)
                val scoped=Retrieval.admittedCandidates(improved.candidates)
                val prepared=Prompt.prepare(query,packs,scoped,tokenizer)
                val expected=reference.getJSONArray("expected_selected_chunk_ids")
                assertEquals((0 until expected.length()).map { expected.getString(it) },prepared.evidence.map { it.chunk.id })
                assertTrue(prepared.evidence.all { it.relevant })
                assertEquals(1,prepared.evidence.size)
                val reversed=Retrieval.retrieve(packs.reversed(),query,vector,candidateWise=true)
                assertEquals(scoped.map { it.originKey },Retrieval.admittedCandidates(reversed.candidates).map { it.originKey })
                File(context.filesDir,"focused-admission-result.json").writeText(JSONObject()
                    .put("status","PASS").put("actual_android_sqlite",true).put("host_real_embedding_vectors",true)
                    .put("phone_encoder_or_generator_calls",0).put("synthetic_tokenizer",true)
                    .put("raw_candidates",improved.candidates.size).put("selected",prepared.evidence.size)
                    .put("legacy_error",failure.state).put("admission_profile","candidate-admission-v2").toString(2))
            }
        } finally { root.deleteRecursively() }
    }
}
