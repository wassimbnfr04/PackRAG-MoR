package org.packrag.packs

import java.io.File
import java.nio.file.Files
import java.util.zip.ZipFile
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class UnsignedArchiveTest {
    @Test fun unsignedEnvelopeIsExplicitAndReleasePolicyCannotEnableIt() {
        val root=Files.createTempDirectory("unsigned-archive-").toFile()
        try {
            val source=File(System.getProperty("packrag.repo"),"artifacts/v1.3/m1/smoke-0001/developer-pack/walking-skeleton.kpack")
            val unsigned=File(root,"unsigned.kpack")
            ZipFile(source).use { zip -> ZipOutputStream(unsigned.outputStream()).use { output ->
                zip.entries().asSequence().filter { it.name!="manifest.sig" }.forEach { entry ->
                    output.putNextEntry(ZipEntry(entry.name).apply { method=ZipEntry.STORED;size=entry.size;compressedSize=entry.size;crc=entry.crc })
                    zip.getInputStream(entry).use { it.copyTo(output) };output.closeEntry()
                }
            } }
            ArchivePolicy.audit(unsigned,true)
            assertThrows(IllegalArgumentException::class.java) { ArchivePolicy.audit(unsigned) }
            assertThrows(IllegalArgumentException::class.java) { PackVerifier(emptyList(),JSONObject(),"",false,true) }
        } finally { root.deleteRecursively() }
    }
}
