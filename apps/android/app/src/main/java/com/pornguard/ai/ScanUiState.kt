package com.pornguard.ai

sealed interface ScanUiState {
    data object NotStarted : ScanUiState
    data object Unavailable : ScanUiState
    data object Error : ScanUiState
    data object Uncertain : ScanUiState
    data object Flagged : ScanUiState
    data object Safe : ScanUiState
}

/** Map only the five canonical shared result states; unknown values stay unmapped. */
fun scanUiStateFromContractStatus(status: String): ScanUiState? = when (status) {
    "safe" -> ScanUiState.Safe
    "flagged" -> ScanUiState.Flagged
    "uncertain" -> ScanUiState.Uncertain
    "unavailable" -> ScanUiState.Unavailable
    "error" -> ScanUiState.Error
    else -> null
}

fun ScanUiState.label(): String = when (this) {
    ScanUiState.NotStarted -> "Not scanned"
    ScanUiState.Unavailable -> "AI scanning unavailable"
    ScanUiState.Error -> "Scan could not be completed"
    ScanUiState.Uncertain -> "Result uncertain"
    ScanUiState.Flagged -> "Review recommended"
    ScanUiState.Safe -> "No issue detected"
}
