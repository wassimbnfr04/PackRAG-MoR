package org.packrag.product

import android.net.Uri
import android.view.WindowManager
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.v2.createEmptyComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

@RunWith(AndroidJUnit4::class)
class PolishedAppUiTest {
    @get:Rule val compose = createEmptyComposeRule()
    private val support = ProductUiTestSupport

    @Test
    fun setupPackDetailsAndFiltersAtDefaultAndLargeFont() {
        val screenshots = JSONObject()
        support.activity { scenario, model ->
            scenario.onActivity { it.window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) }
            support.ready(compose, model)
            compose.onNodeWithText("Start with a pack").assertIsDisplayed()
            compose.onNodeWithTag("query-submit").assertIsNotEnabled()
            compose.onNodeWithTag("completed-diagnostics").assertDoesNotExist()
            screenshots.put("welcome", saveScreen("welcome"))

            click("app-menu")
            click("local-assets-open")
            compose.onNodeWithTag("local-assets-title").assertIsDisplayed()
            compose.onNodeWithTag("local-asset-GENERATOR").assertIsDisplayed()
            compose.onAllNodesWithText("SHA256", substring = true).assertCountEquals(0)
            screenshots.put("offline-files", saveScreen("offline-files"))
            click("local-assets-back")

            click("manage-packs")
            compose.onNodeWithText("No packs installed").assertIsDisplayed()
            compose.onNodeWithTag("import-kpack").assertIsDisplayed()
            // The real pack import runs through the same ViewModel entry point used by the picker.
            withPackFile { input ->
                scenario.onActivity { model.importPack(Uri.fromFile(input)) }
                support.ready(compose, model)
            }
            val pack = model.state.value.installed.single()
            assertTrue(pack.active)
            assertEquals("org.packrag.dev.labour.l3", pack.id)
            compose.onNodeWithText("In use").assertIsDisplayed()
            compose.onNodeWithText("Moroccan Labour Code").assertIsDisplayed()
            compose.onAllNodesWithText("Manifest SHA-256", substring = true).assertCountEquals(0)
            screenshots.put("knowledge-packs", saveScreen("knowledge-packs"))

            click("details-${pack.tag}")
            support.ready(compose, model)
            compose.onNodeWithText("Publisher unverified").performScrollTo().assertIsDisplayed()
            compose.onNodeWithTag("pack-technical-toggle").assertExists()
            compose.onAllNodesWithText("Manifest SHA-256", substring = true).assertCountEquals(0)
            click("deactivate-${pack.tag}", scroll = true)
            support.ready(compose, model)
            assertTrue(model.state.value.packs.isEmpty())
            compose.onNodeWithText("Available on this device").assertIsDisplayed()
            click("details-${pack.tag}", scroll = true)
            support.ready(compose, model)
            click("activate-${pack.tag}", scroll = true)
            support.ready(compose, model)
            assertEquals(1, model.state.value.packs.size)
            click("packs-back-answer")
            compose.onNodeWithTag("query-question").assertIsDisplayed()
        }
        support.activity(ProductUiLayout(2f, 320)) { scenario, model ->
            scenario.onActivity { it.window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) }
            support.ready(compose, model)
            click("query-controls-toggle")
            compose.onNodeWithTag("query-date").performScrollTo().performTextReplacement("2026-11-22")
            compose.onNodeWithTag("query-jurisdiction").performScrollTo().performTextReplacement("MA")
            support.hideKeyboard(scenario)
            click("query-current-law", scroll = true)
            screenshots.put("large-font-filters", saveScreen("large-font-filters"))
            click("filters-done", scroll = true)
            compose.onNodeWithTag("query-question").performTextReplacement("What is in my pack?")
            click("query-submit")
            support.ready(compose, model)
            assertEquals("NO_ACTIVE_PACK", model.state.value.answer?.state)
            assertEquals(0, model.state.value.trace?.emittedTokens)
            assertEquals("MA", model.state.value.submission?.query?.jurisdiction)
            assertEquals("2026-11-22", model.state.value.submission?.query?.asOf)
            assertEquals(true, model.state.value.submission?.query?.currentLaw)
            compose.onNodeWithText("Add or activate a pack that covers your question.").assertExists()
        }
        record("setup", JSONObject().put("screenshots", screenshots)
            .put("actual_pack_import", true).put("large_font", 2).put("scope_width_dp", 320)
            .put("used_native_generation", false))
    }

    @Test
    fun actualAnswerOpensTheCanonicalPassageAndReturnsToChat() {
        val screenshots = JSONObject()
        lateinit var result: JSONObject
        withPackFile { input ->
            support.activity(prepare = { root ->
                ProductSession(support.context, root, ProductConfiguration.keys(support.context), developerMode = true,
                    allowUnsignedDevelopment = true).use { session -> session.registry.activate(input) }
            }) { scenario, model ->
                scenario.onActivity { it.window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) }
                support.ready(compose, model)
                assertFalse("Install the four pinned files in the preview package before the real model test.",
                    model.state.value.needsOfflineSetup)
                val question = "Mon ancien service ouvre de nouveau le même poste dix mois après la réduction d'effectif qui m'a touché. " +
                    "J'étais permanent. Ai-je une priorité et y a-t-il une condition si on me rappelle ?"
                compose.onNodeWithTag("query-question").performTextReplacement(question)
                click("query-submit")
                compose.waitUntil(30_000) { model.state.value.busy || model.state.value.completedResultId != null }
                support.ready(compose, model)
                val state = model.state.value
                val answer = requireNotNull(state.answer)
                val trace = requireNotNull(state.trace)
                assertEquals("ANSWER_ACCEPTED", answer.state)
                assertTrue(trace.emittedTokens > 0)
                val source = answer.sources.first { it.sourceId?.endsWith(":art508") == true }
                val resultId = requireNotNull(state.completedResultId)
                compose.onNodeWithTag("answer-text-$resultId").assertExists()
                compose.onNodeWithTag("completed-diagnostics").assertDoesNotExist()
                screenshots.put("cited-answer", saveScreen("cited-answer"))
                val sourceTag = "source-$resultId-${source.evidenceId}"
                compose.onNodeWithTag(sourceTag).performScrollTo().performClick()
                compose.onNodeWithTag("source-canonical-text").assertTextEquals(source.canonicalText).assertIsDisplayed()
                compose.onNodeWithTag("source-details").assertDoesNotExist()
                compose.onNodeWithTag("copy-source").assertIsDisplayed()
                screenshots.put("source-passage", saveScreen("source-passage"))
                click("source-details-toggle", scroll = true)
                compose.onNodeWithTag("source-details").assertExists()
                click("source-back-answer")
                compose.onNodeWithTag("query-question").assertIsDisplayed()
                assertEquals(resultId, model.state.value.completedResultId)
                result = JSONObject().put("question", question).put("answer", answer.text)
                    .put("answer_state", answer.state).put("source_title", source.title)
                    .put("canonical", source.canonicalText).put("prompt_tokens", trace.prefillTokens)
                    .put("emitted_tokens", trace.emittedTokens).put("pipeline_ms", trace.totalMs)
                    .put("source_opens_and_returns", true).put("screenshots", screenshots).put("used_native_generation", true)
            }
        }
        record("question", result)
    }

    private fun click(tag: String, scroll: Boolean = false) {
        val node = compose.onNodeWithTag(tag)
        if (scroll) node.performScrollTo()
        node.performClick()
    }

    private fun saveScreen(name: String): JSONObject = support.screenshot(compose, "polished-$name.png")

    private fun record(name: String, data: JSONObject) {
        File(support.context.filesDir, "polished-$name.json").writeText(data.put("status", "PASS").toString(2))
    }

    private fun withPackFile(use: (File) -> Unit) {
        val input = File.createTempFile("polished-labour-", ".kpack", support.context.cacheDir)
        try {
            support.instrument.context.assets.open("s24-labour.kpack").use { source ->
                input.outputStream().use { source.copyTo(it) }
            }
            use(input)
        } finally {
            input.delete()
        }
    }
}
