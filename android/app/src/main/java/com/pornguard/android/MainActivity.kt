package com.pornguard.android

import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            PornGuardTheme {
                PornGuardApp()
            }
        }
    }
}

private enum class AppTab(val label: String, val symbol: String) {
    HOME("Home", "⌂"),
    SCAN("Scan", "◎"),
    PROTECTION("Protection", "◇"),
    HISTORY("History", "◷")
}

@Composable
private fun PornGuardTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = Color(0xFFB9F36A),
            onPrimary = Color(0xFF17210A),
            background = Color(0xFF0B0D0C),
            surface = Color(0xFF151917),
            onSurface = Color(0xFFF1F4F0)
        ),
        content = content
    )
}

@Composable
private fun PornGuardApp() {
    var selectedTab by rememberSaveable { mutableStateOf(AppTab.HOME) }
    var selectedImage by rememberSaveable { mutableStateOf<Uri?>(null) }

    val imagePicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri ->
        selectedImage = uri
        if (uri != null) selectedTab = AppTab.SCAN
    }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = MaterialTheme.colorScheme.background
    ) {
        Column(modifier = Modifier.fillMaxSize()) {
            Column(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth()
                    .padding(horizontal = 22.dp, vertical = 24.dp)
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Column {
                        Text("◉  PORNGUARD AI", fontSize = 12.sp, color = Color(0xFFB9F36A))
                        Text("Your space. Your control.", style = MaterialTheme.typography.bodySmall,
                            color = Color(0xFF9AA49C))
                    }
                    Text("LOCAL FIRST", fontSize = 10.sp, color = Color(0xFF9AA49C))
                }
                Spacer(Modifier.height(32.dp))
                when (selectedTab) {
                    AppTab.HOME -> HomeScreen(onScan = { imagePicker.launch("image/*") })
                    AppTab.SCAN -> ScanScreen(
                        selectedImage = selectedImage,
                        onChooseImage = { imagePicker.launch("image/*") }
                    )
                    AppTab.PROTECTION -> InformationScreen(
                        title = "Protection preferences",
                        body = "Website and keyword lists will apply only inside features that PornGuard explicitly supports. They do not automatically filter every Android app or all browser traffic."
                    )
                    AppTab.HISTORY -> InformationScreen(
                        title = "Activity",
                        body = "Your local scan history will appear here after scanning is implemented. No scan results are being generated or stored in this development build."
                    )
                }
            }
            NavigationBar(containerColor = Color(0xFF121613)) {
                AppTab.entries.forEach { tab ->
                    NavigationBarItem(
                        selected = selectedTab == tab,
                        onClick = { selectedTab = tab },
                        icon = { Text(tab.symbol, fontSize = 19.sp) },
                        label = { Text(tab.label) }
                    )
                }
            }
        }
    }
}

@Composable
private fun HomeScreen(onScan: () -> Unit) {
    Text("A calmer, more intentional digital space.", style = MaterialTheme.typography.headlineMedium)
    Spacer(Modifier.height(12.dp))
    Text(
        "Start with a private, on-device image check. Protection features will be added only when their behaviour can be clearly explained and tested.",
        color = Color(0xFFAAB4AC)
    )
    Spacer(Modifier.height(28.dp))
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .background(Color(0xFF172019), RoundedCornerShape(24.dp))
            .padding(20.dp)
    ) {
        Text("IMAGE SCANNER", color = Color(0xFFB9F36A), fontSize = 11.sp)
        Spacer(Modifier.height(8.dp))
        Text("AI is not enabled in this build.", style = MaterialTheme.typography.titleLarge)
        Spacer(Modifier.height(6.dp))
        Text(
            "Choose an image to test the private file-selection flow. No classification will be claimed.",
            color = Color(0xFFAAB4AC)
        )
        Spacer(Modifier.height(18.dp))
        Button(onClick = onScan, modifier = Modifier.fillMaxWidth()) {
            Text("Choose an image")
        }
    }
}

@Composable
private fun ScanScreen(selectedImage: Uri?, onChooseImage: () -> Unit) {
    Text("Image scanner", style = MaterialTheme.typography.headlineMedium)
    Spacer(Modifier.height(10.dp))
    Text(
        "The image picker grants access only to the item you choose. This screen does not upload or classify it.",
        color = Color(0xFFAAB4AC)
    )
    Spacer(Modifier.height(24.dp))
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .background(Color(0xFF151917), RoundedCornerShape(20.dp))
            .padding(18.dp)
    ) {
        Text(if (selectedImage == null) "No image selected" else "Image selected",
            style = MaterialTheme.typography.titleMedium)
        if (selectedImage != null) {
            Spacer(Modifier.height(8.dp))
            Text(selectedImage.lastPathSegment ?: "Selected image",
                color = Color(0xFFAAB4AC))
        }
        Spacer(Modifier.height(16.dp))
        Button(onClick = onChooseImage, modifier = Modifier.fillMaxWidth()) {
            Text(if (selectedImage == null) "Select image" else "Choose another image")
        }
        Spacer(Modifier.height(12.dp))
        Text(ScannerAvailability.MODEL_NOT_BUNDLED.userMessage, color = Color(0xFFE9C46A))
        Text(
            "No model is bundled. This is not an AI result, and no safe/unsafe decision has been made.",
            color = Color(0xFFAAB4AC)
        )
    }
}

@Composable
private fun InformationScreen(title: String, body: String) {
    Text(title, style = MaterialTheme.typography.headlineMedium)
    Spacer(Modifier.height(12.dp))
    Text(body, color = Color(0xFFAAB4AC))
}
