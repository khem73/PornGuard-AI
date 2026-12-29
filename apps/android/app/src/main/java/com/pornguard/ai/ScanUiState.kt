package com.pornguard.ai

sealed interface ScanUiState {
    data object NotStarted : ScanUiState
    data object Unavailable : ScanUiState
    data object Error : ScanUiState
    data object Uncertain : ScanUiState
    data object Flagged : ScanUiState
    data object Safe : ScanUiState
}

fun ScanUiState.label(): String = when (this) {
    ScanUiState.NotStarted -> "Not scanned"
    ScanUiState.Unavailable -> "AI scanning unavailable"
    ScanUiState.Error -> "Scan could not be completed"
    ScanUiState.Uncertain -> "Result uncertain"
    ScanUiState.Flagged -> "Review recommended"
    ScanUiState.Safe -> "No issue detected"
}
