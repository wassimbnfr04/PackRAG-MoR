package org.packrag.packs

import java.io.File
import java.io.RandomAccessFile
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.text.Normalizer
import java.util.Locale

object ArchivePolicy {
    const val MAX_ENTRY = 256L * 1024 * 1024
    const val MAX_TOTAL = 512L * 1024 * 1024
    val controls = setOf("manifest.json", "manifest.sig")
    fun safePath(path: String) {
        require(path.isNotEmpty() && !path.startsWith('/') && '\\' !in path && ':' !in path)
        require(Normalizer.normalize(path, Normalizer.Form.NFC) == path)
        for (part in path.split('/')) {
            require(part !in listOf("", ".", "..") && !part.endsWith('.') && !part.endsWith(' '))
            require(part.none { it.code < 32 || it in "<>\"|?*" })
            require(!Regex("(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\\..*)?").matches(part))
        }
        require(path in controls || path in setOf("knowledge.sqlite", "dense.kdx") || path.startsWith("sources/"))
        require(File(path).extension.lowercase(Locale.ROOT) !in setOf("exe", "dll", "so", "py", "js", "sh", "bat", "cmd", "ps1", "jar", "dex", "apk", "sql", "gguf", "onnx", "pt", "safetensors"))
    }

    fun audit(file: File) {
        RandomAccessFile(file, "r").use { input ->
            require(input.length() >= 22)
            val tailSize = minOf(input.length(), 65557).toInt()
            val tail = ByteArray(tailSize)
            input.seek(input.length() - tailSize); input.readFully(tail)
            val view = ByteBuffer.wrap(tail).order(ByteOrder.LITTLE_ENDIAN)
            val end = (tailSize - 22 downTo 0).firstOrNull { view.getInt(it) == 0x06054b50 } ?: error("Missing central directory")
            require(end + 22 + (view.getShort(end + 20).toInt() and 65535) == tailSize)
            require(view.getShort(end + 4).toInt() == 0 && view.getShort(end + 6).toInt() == 0)
            val count = view.getShort(end + 10).toInt() and 65535
            require(count <= 5000 && (view.getShort(end + 8).toInt() and 65535) == count)
            val offset = view.getInt(end + 16).toLong() and 0xffffffffL
            val directoryLength = view.getInt(end + 12).toLong() and 0xffffffffL
            require(offset + directoryLength == input.length() - tailSize + end)
            input.seek(offset)
            val seen = mutableSetOf<String>()
            var total = 0L
            repeat(count) {
                val record = ByteArray(46); input.readFully(record)
                val buffer = ByteBuffer.wrap(record).order(ByteOrder.LITTLE_ENDIAN)
                require(buffer.getInt(0) == 0x02014b50)
                val flags = buffer.getShort(8).toInt() and 65535
                val method = buffer.getShort(10).toInt() and 65535
                require(flags and 1 == 0 && method in setOf(0, 8))
                val size = buffer.getInt(24).toLong() and 0xffffffffL
                require(size <= MAX_ENTRY); total += size; require(total <= MAX_TOTAL)
                val type = (buffer.getInt(38) ushr 16) and 0xf000
                require(type == 0 || type == 0x8000)
                val nameLength = buffer.getShort(28).toInt() and 65535
                val name = ByteArray(nameLength); input.readFully(name)
                val path = name.toString(Charsets.UTF_8)
                require(path.toByteArray(Charsets.UTF_8).contentEquals(name)) { "Invalid UTF-8 path" }
                safePath(path); require(seen.add(path.lowercase(Locale.ROOT))) { "Duplicate ZIP name" }
                input.skipBytes((buffer.getShort(30).toInt() and 65535) + (buffer.getShort(32).toInt() and 65535))
            }
            require(input.filePointer == offset + directoryLength)
            require(controls.all { it in seen })
        }
    }
}
