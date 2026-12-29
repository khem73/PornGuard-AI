package com.pornguard.ai

import org.junit.Assert.assertEquals
import org.junit.Test

class ScanUiStateTest {
    @Test fun unavailableIsNotReportedAsSafe() {
        assertEquals("AI scanning unavailable", ScanUiState.Unavailable.label())
        assertEquals("No issue detected", ScanUiState.Safe.label())
    }
    @Test fun allStatesHaveDistinctLabels() {
        val labels = listOf(ScanUiState.NotStarted, ScanUiState.Unavailable, ScanUiState.Error,
            ScanUiState.Uncertain, ScanUiState.Flagged, ScanUiState.Safe).map { it.label() }
        assertEquals(6, labels.toSet().size)
    }
}
