package org.packrag.product

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import org.packrag.model.SourceRecord

/** Buffered Android walking slice. Full screens/lifecycle hardening are M3/M4. */
class MainActivity : ComponentActivity() {
    private val model by viewModels<PackRagViewModel>()
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            val state by model.state.collectAsStateWithLifecycle()
            var question by remember { mutableStateOf("") }
            var source by remember { mutableStateOf<SourceRecord?>(null) }
            val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri -> if (uri != null) model.importPack(uri) }
            MaterialTheme {
                Surface {
                    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp)) {
                        Text("PackRAG", style = MaterialTheme.typography.headlineMedium)
                        val canonical = source
                        if (canonical != null) {
                            Button(onClick = { source = null }) { Text("Back to answer") }
                            Text(canonical.title, style = MaterialTheme.typography.titleLarge)
                            Text("${canonical.publisher} · ${canonical.locator}")
                            Text("${canonical.pack.packId}@${canonical.pack.version}")
                            Text(canonical.canonicalText)
                        } else {
                            Text(state.message)
                            state.packs.forEach { Text(it) }
                            Button(onClick = { picker.launch(arrayOf("application/octet-stream", "application/zip")) }, enabled = !state.busy) { Text("Import signed KPack") }
                            OutlinedTextField(value = question, onValueChange = { question = it }, label = { Text("Question") }, enabled = true)
                            Row {
                                Button(onClick = { model.ask(question) }, enabled = question.isNotBlank()) { Text("Ask") }
                                if (state.busy) Button(onClick = model::cancel) { Text("Cancel") }
                            }
                            state.answer?.text?.let { Text(it) }
                            state.answer?.sources?.forEach { record ->
                                Button(onClick = { source = record }) { Text("[${record.evidenceId}] ${record.title} · ${record.locator}") }
                            }
                        }
                    }
                }
            }
        }
    }
}
