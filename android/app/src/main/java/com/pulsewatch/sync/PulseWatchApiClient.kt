package com.pulsewatch.sync

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

data class IngestResult(
    val success: Boolean,
    val message: String,
    val inserted: Int = 0,
    val deduplicated: Int = 0,
)

class PulseWatchApiClient {
    private val client = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(20, TimeUnit.SECONDS)
        .build()

    private val jsonType = "application/json; charset=utf-8".toMediaType()

    suspend fun login(baseUrl: String, email: String, password: String): Result<String> = withContext(Dispatchers.IO) {
        try {
            val bodyJson = JSONObject().apply {
                put("email", email)
                put("password", password)
            }
            val req = Request.Builder()
                .url("$baseUrl/api/auth/login")
                .post(bodyJson.toString().toRequestBody(jsonType))
                .build()
            client.newCall(req).execute().use { resp ->
                val text = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) {
                    return@withContext Result.failure(Exception("Login failed (${resp.code}): $text"))
                }
                val token = JSONObject(text).getString("access_token")
                Result.success(token)
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun ingestRecords(baseUrl: String, token: String, records: List<JSONObject>): IngestResult =
        withContext(Dispatchers.IO) {
            if (records.isEmpty()) {
                return@withContext IngestResult(true, "No new Health Connect records in window.", 0, 0)
            }
            try {
                val payload = JSONObject().apply {
                    put("device_name", "Fire-Boltt Ninja 2")
                    put("manufacturer", "Fire-Boltt")
                    put("model", "Ninja 2")
                    put("source_package", "com.google.android.apps.healthdata")
                    put("origin_type", "health_connect")
                    put("records", JSONArray(records))
                }
                val req = Request.Builder()
                    .url("$baseUrl/api/health/ingest")
                    .addHeader("Authorization", "Bearer $token")
                    .post(payload.toString().toRequestBody(jsonType))
                    .build()
                client.newCall(req).execute().use { resp ->
                    val text = resp.body?.string().orEmpty()
                    if (!resp.isSuccessful) {
                        return@withContext IngestResult(false, "Sync failed (${resp.code}): $text")
                    }
                    val obj = JSONObject(text)
                    val inserted = obj.optInt("records_inserted", 0)
                    val deduped = obj.optInt("records_deduplicated", 0)
                    IngestResult(true, "Synced: $inserted inserted, $deduped deduplicated", inserted, deduped)
                }
            } catch (e: Exception) {
                IngestResult(false, "Network error: ${e.message}")
            }
        }
}
