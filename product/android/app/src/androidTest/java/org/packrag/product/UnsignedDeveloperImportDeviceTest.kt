package org.packrag.product

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import java.util.UUID
import java.util.zip.ZipFile
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.packrag.packs.*

/** Actual Android SQLite/registry integration, no model loads and no owner data. */
@RunWith(AndroidJUnit4::class)
class UnsignedDeveloperImportDeviceTest {
    @Test fun unsignedInstallQueryReopenAndSignedOnlyRejection() {
        val instrument=InstrumentationRegistry.getInstrumentation();val context=instrument.targetContext
        assertTrue(BuildConfig.ALLOW_DEVELOPMENT_PACKS)
        val root=File(context.filesDir,"unsigned-import-${UUID.randomUUID()}");assertTrue(root.mkdir())
        try {
            val signed=File(root,"source.kpack")
            instrument.context.assets.open("walking-skeleton.kpack").use { input->signed.outputStream().use { input.copyTo(it) } }
            val unsigned=File(root,"unsigned.kpack")
            ZipFile(signed).use { zip->ZipOutputStream(unsigned.outputStream()).use { output->
                zip.entries().asSequence().filter { it.name!="manifest.sig" }.forEach { entry->
                    output.putNextEntry(ZipEntry(entry.name).apply { method=ZipEntry.STORED;size=entry.size;compressedSize=entry.size;crc=entry.crc })
                    zip.getInputStream(entry).use { it.copyTo(output) };output.closeEntry()
                }
            } }
            val profile=context.assets.open("toolchain.lock.json").bufferedReader().use { JSONObject(it.readText()).getJSONObject("embedder").getJSONObject("pack_profile") }
            val schema=context.assets.open("schema.sql").bufferedReader().use { it.readText() }
            val events=mutableListOf<PackImportEvent>()
            val registryRoot=File(root,"registry")
            val verifier=PackVerifier(emptyList(),profile,schema,true,true)
            PackRegistry(registryRoot,verifier).use { registry->
                registry.activate(unsigned,observer={events.add(it)})
                assertEquals("DEVELOPMENT_UNSIGNED",registry.installed().single().trustState)
                assertEquals(1,registry.snapshot().size)
                assertTrue(events.any { it.stage==PackImportStage.UNSIGNED_DEVELOPMENT_MANIFEST && it.state==PackImportState.PASSED })
                assertFalse(events.any { it.stage==PackImportStage.SIGNATURE_AUTHENTICATION })
                val item=registry.installed().single()
                registry.overview(item.packId,item.version,item.manifestHash)
                registry.deactivate(item.packId);registry.activateInstalled(item.packId,item.version)
            }
            PackRegistry(registryRoot,verifier).use { registry->
                assertEquals(1,registry.snapshot().size)
                assertEquals("DEVELOPMENT_UNSIGNED",registry.installed().single().trustState)
            }
            assertThrows(PackImportRejected::class.java) { PackVerifier(emptyList(),profile,schema,true).stage(unsigned,File(root,"signed-only")) }
            assertThrows(PackImportRejected::class.java) { verifier.stage(signed,File(root,"unknown-signer")) }
            File(context.filesDir,"improvement-unsigned-import-result.json").writeText(JSONObject()
                .put("status","PASS").put("actual_android_registry",true).put("model_calls",0)
                .put("publisher_authenticated",false).put("test","UnsignedDeveloperImportDeviceTest").toString(2))
        } finally { root.deleteRecursively() }
    }
}
