package com.pulsewatch.sync

import android.content.Context
import androidx.health.connect.client.HealthConnectClient
import androidx.health.connect.client.permission.HealthPermission
import androidx.health.connect.client.records.HeartRateRecord
import androidx.health.connect.client.records.OxygenSaturationRecord
import androidx.health.connect.client.records.SleepSessionRecord
import androidx.health.connect.client.records.StepsRecord
import androidx.health.connect.client.request.ReadRecordsRequest
import androidx.health.connect.client.time.TimeRangeFilter
import org.json.JSONObject
import java.time.Duration
import java.time.Instant
import java.time.ZoneId
import java.time.temporal.ChronoUnit

class HealthConnectSyncManager(private val context: Context) {

    val requiredPermissions = setOf(
        HealthPermission.getReadPermission(HeartRateRecord::class),
        HealthPermission.getReadPermission(StepsRecord::class),
        HealthPermission.getReadPermission(SleepSessionRecord::class),
        HealthPermission.getReadPermission(OxygenSaturationRecord::class),
    )

    fun isAvailable(): Boolean {
        return HealthConnectClient.getSdkStatus(context) == HealthConnectClient.SDK_AVAILABLE
    }

    suspend fun hasAllPermissions(): Boolean {
        if (!isAvailable()) return false
        val client = HealthConnectClient.getOrCreate(context)
        val granted = client.permissionController.getGrantedPermissions()
        return granted.containsAll(requiredPermissions)
    }

    suspend fun readRecentRecords(daysBack: Long = 7): List<JSONObject> {
        val client = HealthConnectClient.getOrCreate(context)
        val now = Instant.now()
        val start = now.minus(daysBack, ChronoUnit.DAYS)
        val timeRange = TimeRangeFilter.between(start, now)
        val out = mutableListOf<JSONObject>()

        // 1. Heart Rate (Fire-Boltt Ninja 2 -> Da Fit -> Google Fit -> Health Connect)
        val hrResp = client.readRecords(ReadRecordsRequest(HeartRateRecord::class, timeRange))
        for (record in hrResp.records) {
            val sourcePkg = record.metadata.dataOrigin.packageName
            val deviceModel = record.metadata.device?.model ?: "Fire-Boltt Ninja 2"
            for (sample in record.samples) {
                out.add(
                    JSONObject().apply {
                        put("metric_type", "heart_rate")
                        put("value", sample.beatsPerMinute.toDouble())
                        put("unit", "bpm")
                        put("recorded_at", sample.time.toString())
                        put("source_package", sourcePkg)
                        put("source_device", deviceModel)
                        put("origin_type", "health_connect")
                        put("is_simulated", false)
                        put("external_record_id", "${record.metadata.id}_${sample.time.toEpochMilli()}")
                    }
                )
            }
        }

        // 2. Steps (preserving Health Connect record ID to prevent duplicate counting)
        val stepsResp = client.readRecords(ReadRecordsRequest(StepsRecord::class, timeRange))
        for (record in stepsResp.records) {
            val sourcePkg = record.metadata.dataOrigin.packageName
            val deviceModel = record.metadata.device?.model ?: "Fire-Boltt Ninja 2"
            out.add(
                JSONObject().apply {
                    put("metric_type", "steps")
                    put("value", record.count.toDouble())
                    put("unit", "steps")
                    put("recorded_at", record.startTime.toString())
                    put("end_time", record.endTime.toString())
                    put("source_package", sourcePkg)
                    put("source_device", deviceModel)
                    put("origin_type", "health_connect")
                    put("is_simulated", false)
                    put("external_record_id", record.metadata.id)
                }
            )
        }

        // 3. Sleep Sessions (only if actual Health Connect sleep records exist)
        val sleepResp = client.readRecords(ReadRecordsRequest(SleepSessionRecord::class, timeRange))
        val zone = ZoneId.systemDefault()
        for (record in sleepResp.records) {
            val durationMin = Duration.between(record.startTime, record.endTime).toMinutes().toDouble()
            if (durationMin >= 10) {
                val startLocal = record.startTime.atZone(zone)
                val endLocal = record.endTime.atZone(zone)
                out.add(
                    JSONObject().apply {
                        put("metric_type", "sleep_duration")
                        put("value", durationMin)
                        put("unit", "min")
                        put("recorded_at", record.startTime.toString())
                        put("end_time", record.endTime.toString())
                        put("bedtime_minute_of_day", startLocal.hour * 60 + startLocal.minute)
                        put("wake_minute_of_day", endLocal.hour * 60 + endLocal.minute)
                        put("source_package", record.metadata.dataOrigin.packageName)
                        put("source_device", record.metadata.device?.model ?: "Health Connect")
                        put("origin_type", "health_connect")
                        put("is_simulated", false)
                        put("external_record_id", record.metadata.id)
                    }
                )
            }
        }

        // 4. SpO2 (only if actual Health Connect oxygen saturation records exist)
        val spo2Resp = client.readRecords(ReadRecordsRequest(OxygenSaturationRecord::class, timeRange))
        for (record in spo2Resp.records) {
            out.add(
                JSONObject().apply {
                    put("metric_type", "spo2")
                    put("value", record.percentage.value)
                    put("unit", "%")
                    put("recorded_at", record.time.toString())
                    put("source_package", record.metadata.dataOrigin.packageName)
                    put("source_device", record.metadata.device?.model ?: "Health Connect")
                    put("origin_type", "health_connect")
                    put("is_simulated", false)
                    put("external_record_id", record.metadata.id)
                }
            )
        }

        return out
    }
}
