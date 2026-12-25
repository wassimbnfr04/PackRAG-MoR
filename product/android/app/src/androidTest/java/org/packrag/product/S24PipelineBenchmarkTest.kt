package org.packrag.product

import android.content.Intent
import android.graphics.Bitmap
import android.os.SystemClock
import android.os.Bundle
import android.view.accessibility.AccessibilityNodeInfo
import android.graphics.Rect
import android.view.MotionEvent
import android.view.InputDevice
import androidx.lifecycle.ViewModelProvider
import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.packrag.generator.GenerationPolicy

@RunWith(AndroidJUnit4::class)
class S24PipelineBenchmarkTest {

    @Test fun fullAppColdWarmSourceAndUnsupported() {
        val instrument = InstrumentationRegistry.getInstrumentation()
        val context = instrument.targetContext
        val directory = File(context.filesDir, "s24-benchmark-2026-11-17-0006")
        check(!directory.exists()) { "Benchmark result already exists" }
        check(directory.mkdir())
        val results = JSONArray()
        val report = JSONObject().put("status", "RUNNING").put("queries", results).put("cpu_threads",BuildConfig.GENERATOR_THREADS)
        val output = File(directory, "results.json")
        fun save() { output.writeText(report.toString(2)) }
        save()
        val input = File(context.cacheDir, "s24-labour-benchmark.kpack")
        try {
            instrument.context.assets.open("s24-labour.kpack").use { stream ->
                input.outputStream().use { stream.copyTo(it) }
            }
            val policy = GenerationPolicy.rankedSixDemo(
                context.assets.open("generation-profile-ranked-six-fr-demo-v1.json").use { it.readBytes() })
            val importStart = SystemClock.elapsedRealtime()
            ProductSession(context, ProductConfiguration.defaultRoot(context),
                ProductConfiguration.keys(context), true, generationPolicy=policy,
                allowUnsignedDevelopment=true).use {
                val existing = it.registry.snapshot()
                if (existing.isEmpty()) it.registry.activate(input)
                else {
                    check(existing.size == 1 && existing.single().id == "org.packrag.dev.labour.l3")
                    check(existing.single().manifestHash == "93cfe387cd6a98a09d451153d277c67696f7ca458f304785d18fa3865aa02568")
                }
            }
            report.put("pack_import_ms", SystemClock.elapsedRealtime() - importStart)
            report.put("pack_import", "ACTIVATE_IF_EMPTY_ELSE_VERIFY_EXISTING_IDENTITY")
            save()
        } finally {
            input.delete()
        }
        val scenario = ActivityScenario.launch<MainActivity>(Intent(context, MainActivity::class.java))
        try {
            lateinit var model: PackRagViewModel
            scenario.onActivity { it.window.addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); model = ViewModelProvider(it)[PackRagViewModel::class.java] }
            fun waitFor(timeout: Long, predicate: () -> Boolean) {
                val deadline = SystemClock.uptimeMillis() + timeout
                while (!predicate()) {
                    check(SystemClock.uptimeMillis() < deadline) { "Timed out waiting for app state" }
                    SystemClock.sleep(100)
                }
                instrument.waitForIdleSync()
            }
            fun find(predicate: (AccessibilityNodeInfo) -> Boolean): AccessibilityNodeInfo? {
                fun visit(node: AccessibilityNodeInfo?): AccessibilityNodeInfo? {
                    if (node == null) return null
                    if (predicate(node)) return node
                    for (index in 0 until node.childCount) {
                        val found = visit(node.getChild(index))
                        if (found != null) return found
                    }
                    return null
                }
                return visit(instrument.uiAutomation.rootInActiveWindow)
            }
            fun click(tag: String) {
                repeat(12) {
                    val found = find { node ->
                        when {
                            tag == "query-submit" -> node.contentDescription?.toString() == "Ask"
                            tag == "source-back-answer" -> node.text?.toString() == "Back to answer"
                            tag.startsWith("source-") -> node.text?.toString()?.startsWith("[S1] Code du travail") == true
                            else -> false
                        }
                    }
                    if (found != null) {
                        val bounds = Rect()
                        found.getBoundsInScreen(bounds)
                        val now = SystemClock.uptimeMillis()
                        val down = MotionEvent.obtain(now, now, MotionEvent.ACTION_DOWN,
                            bounds.exactCenterX(), bounds.exactCenterY(), 0)
                        val up = MotionEvent.obtain(now, now + 80, MotionEvent.ACTION_UP,
                            bounds.exactCenterX(), bounds.exactCenterY(), 0)
                        down.source = InputDevice.SOURCE_TOUCHSCREEN
                        up.source = InputDevice.SOURCE_TOUCHSCREEN
                        try {
                            check(instrument.uiAutomation.injectInputEvent(down, true))
                            check(instrument.uiAutomation.injectInputEvent(up, true))
                        } finally { down.recycle(); up.recycle() }
                        SystemClock.sleep(600)
                        instrument.waitForIdleSync()
                        return
                    }
                    find { node -> node.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
                    SystemClock.sleep(150)
                }
                error("Control not visible: $tag")
            }
            fun replace(tag: String, text: String) {
                check(tag == "query-question")
                val edit = find { it.isEditable } ?: error("Question entry is not visible")
                check(edit.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT,
                    Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, text) }))
                instrument.waitForIdleSync()
            }
            waitFor(60_000) { !model.state.value.busy && model.state.value.packs.isNotEmpty() }
            waitFor(30_000) { find { it.isEditable } != null }
            val question = "Mon ancien service ouvre de nouveau le même poste dix mois après la réduction d'effectif qui m'a touché. J'étais permanent. Ai-je une priorité et y a-t-il une condition si on me rappelle ?"
            val queries = listOf(
                "cold" to question,
                "warm" to question,
                "unsupported" to "J'ai une cafetière au travail dont le réservoir fuit. Quelle taille de joint faut-il commander pour la réparer ?")
            queries.forEach { (label, query) ->
                replace("query-question", query)
                val priorId = model.state.value.completedResultId
                val submittedAt = SystemClock.elapsedRealtime()
                click("query-submit")
                waitFor(30_000) { model.state.value.busy || model.state.value.completedResultId != priorId }
                waitFor(1_200_000) {
                    !model.state.value.busy && model.state.value.completedResultId != priorId
                }
                val wall = SystemClock.elapsedRealtime() - submittedAt
                SystemClock.sleep(600)
                waitFor(30_000) { find { it.contentDescription?.toString() == "Ask" } != null }
                val state = model.state.value
                val trace = checkNotNull(state.trace)
                val answer = checkNotNull(state.answer)
                val evidence = JSONArray()
                trace.evidence.forEach { source ->
                    evidence.put(JSONObject().put("id", source.chunk.id)
                        .put("source_id", source.chunk.sourceId).put("text", source.chunk.canonicalText))
                }
                val sources = JSONArray()
                answer.sources.forEach { source ->
                    sources.put(JSONObject().put("label", source.evidenceId).put("locator", source.locator))
                }
                val row = JSONObject().put("case", label).put("question", query)
                    .put("state", answer.state).put("final", answer.text ?: JSONObject.NULL)
                    .put("submit_to_completed_observed_ms", wall).put("pipeline_ms", trace.totalMs)
                    .put("prefill_tokens", trace.prefillTokens).put("evidence_tokens", trace.evidenceTokens)
                    .put("emitted_tokens", trace.emittedTokens)
                    .put("reasoning_tokens", trace.reasoningTokens ?: JSONObject.NULL)
                    .put("final_and_terminal_tokens", trace.finalAndTerminalTokens ?: JSONObject.NULL)
                    .put("prefill_ms", trace.prefillMs ?: JSONObject.NULL)
                    .put("decode_ms", trace.decodeWallMs ?: JSONObject.NULL)
                    .put("first_emitted_token_ms", trace.firstEmittedTokenMs ?: JSONObject.NULL)
                    .put("initialization_ms", trace.initializationMs)
                    .put("evidence", evidence).put("sources", sources)
                    .put("profile", trace.evidenceContext?.profile?.profileId)
                    .put("embedding_ms", trace.diagnostics?.embeddingMs ?: JSONObject.NULL)
                    .put("retrieval_ms", trace.diagnostics?.retrievalMs ?: JSONObject.NULL)
                    .put("admission_ms", trace.diagnostics?.admissionMs ?: JSONObject.NULL)
                results.put(row)
                save()
                instrument.uiAutomation.takeScreenshot()?.let { image ->
                    File(directory, "$label-answer.png").outputStream().use {
                        image.compress(Bitmap.CompressFormat.PNG, 100, it)
                    }
                    image.recycle()
                }
                if (label == "cold" && answer.sources.isNotEmpty()) {
                    val source = answer.sources.first()
                    click("source-" + state.completedResultId + "-" + source.evidenceId)
                    instrument.waitForIdleSync()
                    instrument.uiAutomation.takeScreenshot()?.let { image ->
                        File(directory, "cold-source.png").outputStream().use {
                            image.compress(Bitmap.CompressFormat.PNG, 100, it)
                        }
                        image.recycle()
                    }
                    instrument.uiAutomation.executeShellCommand("input keyevent 4").close()
                    SystemClock.sleep(600)
                    waitFor(30_000) { find { it.isEditable } != null }
                    row.put("source_open_and_back", true)
                    save()
                }
                assertNotEquals("Runtime failed for $label", "RUNTIME_ERROR", answer.state)
            }
            report.put("status", "COMPLETE").put("actual_app_ui", true)
                .put("actual_onnx_embedding", true).put("actual_native_generation", true)
            save()
        } catch (failure: Throwable) {
            report.put("status", "FAILED").put("error", failure.toString())
            save()
            throw failure
        } finally {
            scenario.close()
        }
    }
}
