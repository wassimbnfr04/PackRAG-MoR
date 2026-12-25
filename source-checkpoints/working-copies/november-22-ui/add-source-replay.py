from pathlib import Path
import hashlib
import json
import sys

project = Path(sys.argv[1])
demo = Path(sys.argv[2])
capture = demo / "artifacts/s24-2026-11-17-0001/run-0006/results.json"
payload = capture.read_bytes()
cold = json.loads(payload)["queries"][0]
assert cold["state"] == "ANSWER_ACCEPTED"
citation = cold["sources"][0]
source = next(row for row in cold["evidence"] if row["source_id"] == citation["locator"])
assert citation["label"] == "S1" and citation["locator"].endswith(":art508")
record = {
    "capture_sha256": hashlib.sha256(payload).hexdigest(),
    "original_device": "Samsung S24 Ultra",
    "model_generation_recorded_at": "2026-11-17",
    "question": cold["question"],
    "final": cold["final"],
    "canonical_text": source["text"],
    "source_id": source["source_id"],
    "chunk_id": source["id"],
    "evidence_id": citation["label"],
}
test_root = project / "product/android/app/src/androidTest"
(test_root / "assets/classic-ui-answer-replay.json").write_text(
    json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
)
path = test_root / "java/org/packrag/product/PolishedAppUiTest.kt"
contents = path.read_text(encoding="utf-8").replace("import java.io.File\n", """import java.io.File
import kotlinx.coroutines.flow.MutableStateFlow
import org.packrag.model.Answer
import org.packrag.model.PackIdentity
import org.packrag.model.SourceLocation
import org.packrag.model.SourceRecord
""")
anchor = "    private fun click(tag: String, scroll: Boolean = false) {"
addition = '''    /** Exercises the full activity and citation UI with a saved, real phone answer. */
    @Test
    fun capturedPhoneAnswerOpensCanonicalPassageAndReturnsToChat() {
        val captured = support.instrument.context.assets.open("classic-ui-answer-replay.json").bufferedReader().use {
            JSONObject(it.readText())
        }
        val identity = PackIdentity("org.packrag.dev.labour.l3", "0.1.0",
            "93cfe387cd6a98a09d451153d277c67696f7ca458f304785d18fa3865aa02568")
        val canonical = captured.getString("canonical_text")
        val sourceId = captured.getString("source_id")
        val source = SourceRecord(
            evidenceId = captured.getString("evidence_id"), canonicalText = canonical,
            title = "Code du travail — Article 508", locator = sourceId,
            publisher = "Owner-collected Ma Loi / Adala reference", pack = identity,
            canonicalLanguage = "fr", sourceId = sourceId, chunkId = captured.getString("chunk_id"),
            location = SourceLocation(null, "Article 508", 171L, 171L, 0L, canonical.length.toLong()),
        )
        val answer = Answer("ANSWER_ACCEPTED", captured.getString("final"), listOf(source))
        val submission = SubmittedQuery(submittedQuery(captured.getString("question"), "2026-11-17", "", false), emptyList())
        val resultId = "captured-phone-answer"
        val screenshots = JSONObject()
        support.activity { scenario, model ->
            scenario.onActivity { it.window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) }
            support.ready(compose, model)
            scenario.onActivity {
                // Test-only seeding of the same display state emitted by the regular ViewModel.
                val field = PackRagViewModel::class.java.getDeclaredField("mutable").apply { isAccessible = true }
                @Suppress("UNCHECKED_CAST")
                val state = field.get(model) as MutableStateFlow<UiState>
                state.value = state.value.copy(submission = submission, answer = answer, completedResultId = resultId)
            }
            support.ready(compose, model)
            compose.onNodeWithTag("answer-text-$resultId").assertTextEquals(answer.text!!)
            compose.onNodeWithTag("answer-guidance").assertDoesNotExist()
            compose.onNodeWithTag("completed-diagnostics").assertDoesNotExist()
            compose.onNodeWithTag("source-$resultId-${source.evidenceId}").performScrollTo().assertIsDisplayed()
            screenshots.put("answer", support.screenshot(compose, "classic-replay-answer.png"))
            click("source-$resultId-${source.evidenceId}", scroll = true)
            compose.onNodeWithTag("source-canonical-text").assertTextEquals(canonical).assertIsDisplayed()
            compose.onNodeWithTag("source-details").assertDoesNotExist()
            screenshots.put("source", support.screenshot(compose, "classic-source-passage.png"))
            compose.onNodeWithTag("copy-source").performScrollTo().assertIsDisplayed()
            click("source-details-toggle", scroll = true)
            compose.onNodeWithTag("source-details").assertExists()
            click("source-back-answer", scroll = true)
            compose.onNodeWithTag("query-question").assertIsDisplayed()
            assertEquals(resultId, model.state.value.completedResultId)
        }
        record("replay", JSONObject().put("used_native_generation", false).put("source_open_and_back", true)
            .put("capture_sha256", captured.getString("capture_sha256")).put("source_id", sourceId).put("screenshots", screenshots))
    }

'''
assert contents.count(anchor) == 1
path.write_text(contents.replace(anchor, addition + anchor), encoding="utf-8")
print("Added one test-only replay from the existing native S24 evidence.")

