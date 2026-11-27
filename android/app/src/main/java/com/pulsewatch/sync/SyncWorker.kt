package com.pulsewatch.sync

import android.content.Context
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import java.time.Instant

class SyncWorker(
    appContext: Context,
    params: WorkerParameters,
) : CoroutineWorker(appContext, params) {

    override suspend fun doWork(): Result {
        val prefs = SyncPreferences(applicationContext)
        val token = prefs.authToken ?: return Result.success()

        val hcManager = HealthConnectSyncManager(applicationContext)
        if (!hcManager.hasAllPermissions()) {
            prefs.lastSyncSummary = "Skipped background sync: Health Connect permissions missing."
            return Result.success()
        }

        val records = hcManager.readRecentRecords(daysBack = 3)
        val apiClient = PulseWatchApiClient()
        val res = apiClient.ingestRecords(prefs.backendUrl, token, records)

        if (res.success) {
            prefs.lastSyncTimestamp = Instant.now().toString()
            prefs.lastSyncSummary = res.message
            return Result.success()
        }
        prefs.lastSyncSummary = res.message
        return Result.retry()
    }
}
