package com.pulsewatch.sync

import android.content.Context
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContract
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.health.connect.client.PermissionController
import androidx.work.*
import kotlinx.coroutines.launch
import java.time.Instant
import java.util.concurrent.TimeUnit

class MainActivity : ComponentActivity() {

    private lateinit var prefs: SyncPreferences
    private lateinit var hcManager: HealthConnectSyncManager
    private val apiClient = PulseWatchApiClient()

    private val permissionLauncher = registerForActivityResult(
        PermissionController.createRequestPermissionResultContract()
    ) { _ ->
        // Permission state refreshed in Compose
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        prefs = SyncPreferences(this)
        hcManager = HealthConnectSyncManager(this)

        setContent {
            MaterialTheme {
                Surface(modifier = Modifier.fillMaxSize()) {
                    PulseWatchSyncScreen()
                }
            }
        }
    }

    private fun isInternetConnected(): Boolean {
        val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        val net = cm.activeNetwork ?: return false
        val caps = cm.getNetworkCapabilities(net) ?: return false
        return caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
    }

    private fun schedulePeriodicSync() {
        val constraints = Constraints.Builder()
            .setRequiredNetworkType(NetworkType.CONNECTED)
            .build()
        val request = PeriodicWorkRequestBuilder<SyncWorker>(15, TimeUnit.MINUTES)
            .setConstraints(constraints)
            .build()
        WorkManager.getInstance(this).enqueueUniquePeriodicWork(
            "PulseWatchPeriodicSync",
            ExistingPeriodicWorkPolicy.KEEP,
            request
        )
    }

    @Composable
    fun PulseWatchSyncScreen() {
        val scope = rememberCoroutineScope()
        var backendUrl by remember { mutableStateOf(prefs.backendUrl) }
        var email by remember { mutableStateOf(prefs.patientEmail ?: "") }
        var password by remember { mutableStateOf("") }
        var isLoggedIn by remember { mutableStateOf(prefs.authToken != null) }
        var hasPermissions by remember { mutableStateOf(false) }
        var lastSync by remember { mutableStateOf(prefs.lastSyncTimestamp) }
        var statusMessage by remember { mutableStateOf(prefs.lastSyncSummary) }
        var syncing by remember { mutableStateOf(false) }

        val hcAvailable = hcManager.isAvailable()
        val internetAvailable = isInternetConnected()

        LaunchedEffect(Unit) {
            hasPermissions = hcManager.hasAllPermissions()
        }

        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Text("PulseWatch Health Connect Sync", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
            Text(
                "Fire-Boltt Ninja 2 → Da Fit → Google Fit → Health Connect → PulseWatch",
                style = MaterialTheme.typography.bodySmall
            )

            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("Connection & Permissions", fontWeight = FontWeight.SemiBold)
                    Text("Health Connect SDK: ${if (hcAvailable) "Available" else "Unavailable"}")
                    Text("Health Permissions: ${if (hasPermissions) "Granted" else "Not Granted"}")
                    Text("Internet Status: ${if (internetAvailable) "Connected" else "Offline"}")
                    Text("Last Sync: $lastSync")
                    if (!hasPermissions && hcAvailable) {
                        Button(onClick = { permissionLauncher.launch(hcManager.requiredPermissions) }) {
                            Text("Grant Health Connect Permissions")
                        }
                    }
                }
            }

            OutlinedTextField(
                value = backendUrl,
                onValueChange = {
                    backendUrl = it
                    prefs.backendUrl = it
                },
                label = { Text("Backend URL (e.g. http://192.168.1.10:8000)") },
                modifier = Modifier.fillMaxWidth()
            )

            if (!isLoggedIn) {
                OutlinedTextField(
                    value = email,
                    onValueChange = { email = it },
                    label = { Text("Patient Email") },
                    modifier = Modifier.fillMaxWidth()
                )
                OutlinedTextField(
                    value = password,
                    onValueChange = { password = it },
                    label = { Text("Password") },
                    visualTransformation = PasswordVisualTransformation(),
                    modifier = Modifier.fillMaxWidth()
                )
                Button(
                    onClick = {
                        scope.launch {
                            val res = apiClient.login(backendUrl, email, password)
                            res.onSuccess { token ->
                                prefs.authToken = token
                                prefs.patientEmail = email
                                isLoggedIn = true
                                statusMessage = "Signed in as $email"
                                schedulePeriodicSync()
                            }.onFailure { err ->
                                statusMessage = err.message ?: "Login failed"
                            }
                        }
                    },
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text("Sign In & Link Patient Account")
                }
            } else {
                Text("Signed in as: ${prefs.patientEmail}", fontWeight = FontWeight.Medium)
                Button(
                    enabled = !syncing && hcAvailable && hasPermissions && internetAvailable,
                    onClick = {
                        scope.launch {
                            syncing = true
                            val token = prefs.authToken ?: return@launch
                            val records = hcManager.readRecentRecords(daysBack = 7)
                            val res = apiClient.ingestRecords(backendUrl, token, records)
                            if (res.success) {
                                lastSync = Instant.now().toString()
                                prefs.lastSyncTimestamp = lastSync
                                schedulePeriodicSync()
                            }
                            statusMessage = res.message
                            prefs.lastSyncSummary = res.message
                            syncing = false
                        }
                    },
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text(if (syncing) "Syncing..." else "Manual Sync Now")
                }

                OutlinedButton(
                    onClick = {
                        prefs.authToken = null
                        isLoggedIn = false
                        statusMessage = "Signed out"
                    },
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text("Sign Out")
                }
            }

            if (statusMessage.isNotBlank()) {
                Card(modifier = Modifier.fillMaxWidth()) {
                    Text(
                        text = statusMessage,
                        modifier = Modifier.padding(12.dp),
                        style = MaterialTheme.typography.bodySmall
                    )
                }
            }
        }
    }
}
