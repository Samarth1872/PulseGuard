package com.pulsewatch.sync

import android.content.Context

class SyncPreferences(context: Context) {
    private val prefs = context.getSharedPreferences("pulsewatch_sync_prefs", Context.MODE_PRIVATE)

    var backendUrl: String
        get() = prefs.getString("backend_url", "http://10.0.2.2:8000") ?: "http://10.0.2.2:8000"
        set(value) = prefs.edit().putString("backend_url", value.trimEnd('/')).apply()

    var authToken: String?
        get() = prefs.getString("auth_token", null)
        set(value) = prefs.edit().putString("auth_token", value).apply()

    var patientEmail: String?
        get() = prefs.getString("patient_email", null)
        set(value) = prefs.edit().putString("patient_email", value).apply()

    var lastSyncTimestamp: String
        get() = prefs.getString("last_sync_ts", "Never synced") ?: "Never synced"
        set(value) = prefs.edit().putString("last_sync_ts", value).apply()

    var lastSyncSummary: String
        get() = prefs.getString("last_sync_summary", "") ?: ""
        set(value) = prefs.edit().putString("last_sync_summary", value).apply()
}
