package org.packrag.packs

import androidx.sqlite.driver.bundled.BundledSQLiteDriver
import java.io.Closeable
import java.io.File
import java.util.UUID

/** M2 first-activation registry. Replacement/rollback/fault recovery is the M3 gate. */
class PackRegistry(private val root: File, private val verifier: PackVerifier) : Closeable {
    private val database: androidx.sqlite.SQLiteConnection
    private val active = sortedMapOf<String, ActivePack>()
    private val reopenedRoots = mutableListOf<File>()
    init {
        require(root.exists() || root.mkdirs())
        database = BundledSQLiteDriver().open(File(root, "registry.sqlite").absolutePath)
        execute(database, "CREATE TABLE IF NOT EXISTS active(pack_id TEXT PRIMARY KEY,version TEXT NOT NULL,manifest_hash TEXT NOT NULL,path TEXT NOT NULL)")
        try {
            for (record in rows(database, "SELECT pack_id,version,manifest_hash,path FROM active ORDER BY pack_id")) {
                val original = File(root, record[3]!!)
                require(original.canonicalPath.startsWith(root.canonicalPath + File.separator))
                val checked = File(root, "reopen-${UUID.randomUUID()}")
                val manifest = verifier.stage(File(original, "transport.kpack"), checked)
                reopenedRoots.add(checked)
                val pack = ActivePack(checked, manifest)
                require(pack.id == record[0] && pack.version == record[1] && pack.manifestHash == record[2])
                active[pack.id] = pack
            }
        } catch (error: Throwable) { close(); throw error }
    }

    @Synchronized fun activate(archive: File): ActivePack {
        val stage = File(root, "stage-${UUID.randomUUID()}")
        var pack: ActivePack? = null
        try {
            val manifest = verifier.stage(archive, stage)
            require(manifest.getString("pack_id") !in active) { "M2 first activation cannot replace an active version" }
            val accepted = ActivePack(stage, manifest)
            pack = accepted
            database.prepare("INSERT INTO active(pack_id,version,manifest_hash,path) VALUES(?,?,?,?)").use {
                it.bindText(1, accepted.id); it.bindText(2, accepted.version); it.bindText(3, accepted.manifestHash); it.bindText(4, stage.name); it.step()
            }
            active[accepted.id] = accepted
            return accepted
        } catch (error: Throwable) {
            pack?.close()
            require(stage.canonicalPath.startsWith(root.canonicalPath + File.separator))
            stage.deleteRecursively(); throw error
        }
    }
    @Synchronized fun snapshot(): List<ActivePack> = active.values.toList()
    @Synchronized override fun close() {
        active.values.forEach { it.close() }; active.clear(); database.close()
        reopenedRoots.forEach { require(it.canonicalPath.startsWith(root.canonicalPath + File.separator)); it.deleteRecursively() }
        reopenedRoots.clear()
    }
}
