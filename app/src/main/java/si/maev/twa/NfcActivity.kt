package si.maev.twa

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.nfc.FormatException
import android.nfc.NdefMessage
import android.nfc.NdefRecord
import android.nfc.NfcAdapter
import android.nfc.Tag
import android.nfc.tech.Ndef
import android.nfc.tech.NdefFormatable
import android.os.Bundle
import android.widget.Button
import androidx.core.net.toUri
import java.io.IOException

private const val READER_FLAGS = NfcAdapter.FLAG_READER_NFC_A or NfcAdapter.FLAG_READER_NFC_B or
    NfcAdapter.FLAG_READER_NFC_F or NfcAdapter.FLAG_READER_NFC_V

// Formats a tag identifier like Chrome's `NDEFReadingEvent.serialNumber`, so a tag written here verifies in Chrome and the other way round.
fun nfcSerialNumber(id: ByteArray): String = id.joinToString(":") { "%02x".format(it) }

// Browsers other than Chrome have no Web NFC, so the web app opens `vibetype://nfc?return=<url>` to read a tag's serial number, adding `write=<url>` to also write that URL to the tag.
// The answer opens the return URL with `nfcSerialNumber`, or with `nfcError` set to the `DOMException` name Web NFC would have used.
class NfcActivity : Activity(), NfcAdapter.ReaderCallback {
    private class NfcError(val name: String) : Exception(name)

    private lateinit var returnUri: Uri
    private var writeUri: Uri? = null
    private var isAnswered = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val data = intent.data
        returnUri = data?.getQueryParameter("return")?.let(::ownUri) ?: return finish()
        val write = data.getQueryParameter("write")
        if (write != null) writeUri = ownUri(write) ?: return answer("nfcError", "SyntaxError")

        val adapter = NfcAdapter.getDefaultAdapter(this) ?: return answer("nfcError", "NotSupportedError")
        if (!adapter.isEnabled) return answer("nfcError", "NotReadableError")

        setContentView(R.layout.activity_nfc)
        findViewById<Button>(R.id.nfcCancelButton).setOnClickListener { answer("nfcError", "AbortError") }
    }

    override fun onResume() {
        super.onResume()
        NfcAdapter.getDefaultAdapter(this)?.enableReaderMode(this, this, READER_FLAGS, null)
    }

    override fun onPause() {
        NfcAdapter.getDefaultAdapter(this)?.disableReaderMode(this)
        super.onPause()
    }

    // Runs on a binder thread, where the blocking tag I/O is allowed.
    override fun onTagDiscovered(tag: Tag) {
        val (key, value) = try {
            writeUri?.let { write(tag, it) }
            "nfcSerialNumber" to nfcSerialNumber(tag.id)
        } catch (error: NfcError) {
            "nfcError" to error.name
        } catch (_: FormatException) {
            "nfcError" to "SyntaxError"
        } catch (_: IOException) {
            "nfcError" to "NetworkError"
        }
        runOnUiThread { answer(key, value) }
    }

    private fun write(tag: Tag, uri: Uri) {
        val message = NdefMessage(NdefRecord.createUri(uri))
        Ndef.get(tag)?.use { ndef ->
            ndef.connect()
            if (!ndef.isWritable) throw NfcError("NotAllowedError")
            ndef.writeNdefMessage(message)
            return
        }
        // like Chrome, a blank tag gets formatted on its first write
        NdefFormatable.get(tag)?.use { formatable ->
            formatable.connect()
            formatable.format(message)
            return
        }
        throw NfcError("NotSupportedError")
    }

    private fun answer(key: String, value: String) {
        if (isAnswered) return
        isAnswered = true
        val uri = returnUri.buildUpon().appendQueryParameter(key, value).build()
        startActivity(Intent(Intent.ACTION_VIEW, uri, this, LauncherActivity::class.java))
        finish()
    }

    // Only the web app's own pages count, so no other site can put its link on a tag or send people elsewhere through this activity.
    private fun ownUri(value: String): Uri? =
        value.toUri().takeIf { it.scheme == "https" && it.host == getString(R.string.hostName) }
}
