package org.packrag.product

import android.app.Application
import android.net.Uri
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import java.io.File
import java.time.LocalDate
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import org.packrag.model.Answer
import org.packrag.model.Query

data class UiState(val busy: Boolean = false, val message: String = "No active knowledge pack.", val answer: Answer? = null, val packs: List<String> = emptyList())

class PackRagViewModel(application: Application) : AndroidViewModel(application) {
    private val mutable = MutableStateFlow(UiState())
    val state = mutable.asStateFlow()
    private val mutex = Mutex()
    @Volatile private var session: ProductSession? = null
    private var running: Job? = null
    private var epoch = 0L

    private fun session(): ProductSession {
        if (session == null) {
            val app = getApplication<Application>()
            check(BuildConfig.DEBUG) { "Release trust configuration is not installed" }
            val key = app.assets.open("development-public-key.raw").use { it.readBytes() }
            session = ProductSession(app, File(app.filesDir, "packs"), listOf(key), developerMode = true)
        }
        return session!!
    }
    init { launchAction("Verifying active packs…") { val active = session().registry.snapshot(); UiState(message = if (active.isEmpty()) "No active knowledge pack." else "Ready. Developer pack mode.", packs = active.map { "${it.id}@${it.version}" }) } }

    private fun launchAction(message: String, action: suspend () -> UiState) {
        val ticket = ++epoch
        val previous = running
        session?.cancel(); previous?.cancel()
        mutable.value = mutable.value.copy(busy = true, message = message, answer = null)
        running = viewModelScope.launch {
            previous?.join()
            try {
                val result = withContext(Dispatchers.Default) { mutex.withLock { action() } }
                if (ticket == epoch) mutable.value = result
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (failure: Exception) {
                if (ticket == epoch) mutable.value = mutable.value.copy(busy = false, message = failure.message ?: "Operation failed", answer = Answer("RUNTIME_ERROR"))
            }
        }
    }
    fun ask(question: String) { launchAction("Checking evidence and generating…") {
        val current = session()
        val trace = current.ask(Query(question, LocalDate.now().toString()))
        UiState(message = trace.answer.state, answer = trace.answer, packs = current.registry.snapshot().map { "${it.id}@${it.version}" })
    } }
    fun importPack(uri: Uri) { launchAction("Verifying signed KPack…") {
        withContext(Dispatchers.IO) {
            val app = getApplication<Application>()
            val transport = File(app.cacheDir, "import-${UUID.randomUUID()}.kpack")
            try {
                app.contentResolver.openInputStream(uri)!!.use { input -> transport.outputStream().use { output ->
                    val buffer = ByteArray(65536); var size = 0L
                    while (true) { val count = input.read(buffer); if (count < 0) break
                        size += count; require(size <= 513L * 1024 * 1024); output.write(buffer, 0, count) }
                } }
                val current = session(); current.registry.activate(transport)
                UiState(message = "Pack verified and active. Developer pack mode.", packs = current.registry.snapshot().map { "${it.id}@${it.version}" })
            } finally { transport.delete() }
        }
    } }
    fun cancel() {
        ++epoch; session?.cancel(); running?.cancel()
        mutable.value = mutable.value.copy(busy = false, message = "Cancelled.", answer = Answer("CANCELLED"))
    }
    override fun onCleared() {
        session?.cancel()
        CoroutineScope(SupervisorJob() + Dispatchers.IO).launch { mutex.withLock { session?.close(); session = null } }
        super.onCleared()
    }
}
