package org.packrag.product

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.packrag.generator.GenerationPolicy
import org.packrag.generator.GenerationRequest
import org.packrag.generator.LlamaGenerator

@RunWith(AndroidJUnit4::class)
class S24ThreadBudgetTest {
    @Test fun sameNativeLibraryThreadComparison() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val previous = JSONObject(File(context.filesDir, "s24-benchmark-2026-11-17-0002/results.json").readText())
            .getJSONArray("queries").getJSONObject(0)
        val system = JSONObject(context.assets.open("generation-profile-ranked-six-fr-demo-v1.json")
            .bufferedReader().use { it.readText() }).getString("system_prompt")
        val evidence = previous.getJSONArray("evidence")
        val passages = (0 until evidence.length()).joinToString("\n\n") { index ->
            val item = evidence.getJSONObject(index)
            val article = item.getString("source_id").substringAfterLast("art")
            "[S" + (index + 1) + "] Article " + article + "\n" + item.getString("text")
        }
        val user = "Question:\n" + previous.getString("question") + "\n\nEvidence:\n" + passages
        val rows = JSONArray()
        val output = File(context.filesDir, "s24-thread-comparison-2026-11-17-0001.json")
        fun save(status: String) {
            output.writeText(JSONObject().put("status",status).put("context_tokens",2048)
                .put("output_cap",128).put("synthetic_output_cap_probe",true)
                .put("rows",rows).toString(2))
        }
        save("RUNNING")
        try {
            for (threads in listOf(4,6,8)) {
                LlamaGenerator(File(context.filesDir,"models/LFM2.5-2.6B-QAD-Q4_0.gguf"),
                    File(context.filesDir,"models/chat_template.jinja"),
                    threads=threads, generationPolicy=GenerationPolicy.BASELINE).use { native ->
                    val tokens = native.renderTokens(system,user)
                    assertEquals(923,tokens.size)
                    val emission = native.generate(GenerationRequest(GenerationPolicy.BASELINE,
                        tokens,128,emptyList())) { false }
                    try {
                        rows.put(JSONObject().put("threads",threads).put("prefill_tokens",tokens.size)
                            .put("emitted_tokens",emission.emitted.size).put("stop",emission.stop)
                            .put("prefill_ms",emission.prefillMs).put("decode_ms",emission.decodeWallMs)
                            .put("first_token_ms",emission.firstEmittedTokenMs))
                        save("RUNNING")
                    } finally { emission.buffer.fill(0) }
                }
            }
            save("COMPLETE")
        } catch (failure: Throwable) {
            save("FAILED")
            throw failure
        }
    }
}
