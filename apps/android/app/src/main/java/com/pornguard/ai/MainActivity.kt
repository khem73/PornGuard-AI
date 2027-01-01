package com.pornguard.ai

import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.floatPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.launch

private val ComponentActivity.store by preferencesDataStore(name = "pornguard_settings")
private val OnboardingKey = booleanPreferencesKey("onboarding_complete")
private val SensitivityKey = floatPreferencesKey("sensitivity")
private val Ink = Color(0xFF17242B)
private val Muted = Color(0xFF718087)
private val Canvas = Color(0xFFF5F7F6)
private val Mint = Color(0xFFB8F2D5)
private val Teal = Color(0xFF176B5B)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { PornGuardApp() }
    }
}

private enum class Tab(val title: String, val glyph: String) {
    Home("Home", "⌂"), Scan("Scan", "◎"), Activity("Activity", "◷"), Settings("Settings", "⚙")
}

@Composable
private fun PornGuardApp() {
    val activity = LocalContext.current as ComponentActivity
    val scope = rememberCoroutineScope()
    val prefs by activity.store.data.collectAsState(initial = null)
    val onboardingDone = prefs?.get(OnboardingKey) ?: false
    val sensitivity = prefs?.get(SensitivityKey) ?: 0.55f
    var tab by remember { mutableStateOf(Tab.Home) }
    var selectedImage by remember { mutableStateOf<Uri?>(null) }
    var scanState: ScanUiState by remember { mutableStateOf(ScanUiState.NotStarted) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        selectedImage = uri
        scanState = if (uri == null) ScanUiState.NotStarted else ScanUiState.Unavailable
    }

    MaterialTheme(colorScheme = lightColorScheme(primary = Teal, secondary = Mint, background = Canvas, surface = Color.White, onSurface = Ink)) {
        Surface(Modifier.fillMaxSize(), color = Canvas) {
            if (!onboardingDone) {
                Column(Modifier.fillMaxSize().padding(26.dp), verticalArrangement = Arrangement.SpaceBetween) {
                    Column {
                        BrandHeader()
                        Spacer(Modifier.height(48.dp))
                        Text("A calmer, more intentional digital space.", style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold)
                        Spacer(Modifier.height(14.dp))
                        Text("Choose what to scan and manage your own preferences. Selected images stay on this device.", color = Muted)
                        Spacer(Modifier.height(24.dp))
                        InfoCard("Private by design", "No image uploads, accounts or analytics in this development build.")
                        InfoCard("Clear boundaries", "Your lists do not block traffic in other Android apps.")
                        InfoCard("Honest AI status", "The on-device AI provider is not connected yet.")
                    }
                    Button(onClick = { scope.launch { activity.store.edit { it[OnboardingKey] = true } } }, modifier = Modifier.fillMaxWidth()) {
                        Text("Get started")
                    }
                }
            } else {
                Scaffold(
                    containerColor = Canvas,
                    bottomBar = {
                        NavigationBar(containerColor = Color.White) {
                            Tab.entries.forEach { item ->
                                NavigationBarItem(selected = tab == item, onClick = { tab = item },
                                    icon = { Text(item.glyph) }, label = { Text(item.title) })
                            }
                        }
                    }
                ) { inset ->
                    when (tab) {
                        Tab.Home -> HomeScreen(Modifier.padding(inset), { tab = Tab.Scan }, { tab = Tab.Settings })
                        Tab.Scan -> ScannerScreen(Modifier.padding(inset), selectedImage, scanState) { picker.launch("image/*") }
                        Tab.Activity -> ActivityScreen(Modifier.padding(inset))
                        Tab.Settings -> SettingsScreen(Modifier.padding(inset), sensitivity) { value ->
                            scope.launch { activity.store.edit { it[SensitivityKey] = value } }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun HomeScreen(modifier: Modifier, onScan: () -> Unit, onSettings: () -> Unit) {
    LazyColumn(modifier.fillMaxSize().padding(horizontal = 20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        item { Spacer(Modifier.height(12.dp)); BrandHeader() }
        item {
            Card(colors = CardDefaults.cardColors(containerColor = Ink), shape = RoundedCornerShape(26.dp)) {
                Column(Modifier.padding(24.dp)) {
                    Text("YOUR SPACE, YOUR CHOICE", color = Mint, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
                    Spacer(Modifier.height(12.dp))
                    Text("Protection that stays transparent.", color = Color.White, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                    Spacer(Modifier.height(10.dp))
                    Text("Scan an image you select. Review your preferences. No device-wide blocking is enabled.", color = Color(0xFFD3DFDA))
                    Spacer(Modifier.height(18.dp))
                    Button(onClick = onScan) { Text("Scan an image  →") }
                }
            }
        }
        item { InfoCard("AI engine", "Not connected · no image classification is performed in this build.") }
        item { InfoCard("Your controls", "Local preferences are available. Website and keyword rules are a later feature.") }
        item { TextButton(onClick = onSettings) { Text("Review preferences →") } }
    }
}

@Composable
private fun ScannerScreen(modifier: Modifier, selected: Uri?, state: ScanUiState, onChoose: () -> Unit) {
    Column(modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        BrandHeader()
        Text("Image scanner", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
        Text("Only an image you choose is opened. It is not uploaded.", color = Muted)
        Card(shape = RoundedCornerShape(24.dp)) {
            Column(Modifier.fillMaxWidth().padding(24.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Text("＋", style = MaterialTheme.typography.displayMedium, color = Teal)
                Text(if (selected == null) "Choose an image" else "Image selected", fontWeight = FontWeight.SemiBold)
                Button(onClick = onChoose) { Text("Select from device") }
            }
        }
        InfoCard("Scan status", state.label())
        if (selected != null) Text("AI analysis is unavailable, so no safety verdict is produced.", color = Muted)
    }
}

@Composable
private fun ActivityScreen(modifier: Modifier) {
    Column(modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        BrandHeader()
        Text("Your activity", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
        InfoCard("Nothing here yet", "Local scan history will appear after a real scanner is connected. Nothing is sent anywhere.")
    }
}

@Composable
private fun SettingsScreen(modifier: Modifier, sensitivity: Float, onChange: (Float) -> Unit) {
    Column(modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        BrandHeader()
        Text("Preferences", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
        InfoCard("Sensitivity", "Saved on this device. It has no effect until a verified model is integrated.")
        Text("Sensitivity · ${(sensitivity * 100).toInt()}%", fontWeight = FontWeight.SemiBold)
        Slider(value = sensitivity, onValueChange = onChange, valueRange = 0f..1f)
        InfoCard("Website and keyword rules", "User-managed lists are planned. They will not filter traffic in other apps or browsers.")
        InfoCard("Privacy", "No network permission is declared. Settings are stored locally.")
    }
}

@Composable
private fun BrandHeader() {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Surface(color = Mint, shape = CircleShape, modifier = Modifier.size(44.dp)) {
            Box(contentAlignment = Alignment.Center) {
                Text("P", color = Ink, fontWeight = FontWeight.Black, style = MaterialTheme.typography.titleLarge)
            }
        }
        Column {
            Text("PornGuard AI", color = Ink, fontWeight = FontWeight.Bold, style = MaterialTheme.typography.titleMedium)
            Text("YOUR DIGITAL WELLBEING SPACE", color = Muted, style = MaterialTheme.typography.labelSmall)
        }
    }
}

@Composable
private fun InfoCard(title: String, body: String) {
    Card(shape = RoundedCornerShape(20.dp), colors = CardDefaults.cardColors(containerColor = Color.White)) {
        Column(Modifier.fillMaxWidth().padding(18.dp)) {
            Text(title, fontWeight = FontWeight.SemiBold, color = Ink)
            Spacer(Modifier.height(6.dp))
            Text(body, color = Muted, style = MaterialTheme.typography.bodyMedium)
        }
    }
}
