package com.pornguard.ai

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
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

    @Test fun mapsEveryCanonicalContractState() {
        assertEquals(ScanUiState.Safe, scanUiStateFromContractStatus("safe"))
        assertEquals(ScanUiState.Flagged, scanUiStateFromContractStatus("flagged"))
        assertEquals(ScanUiState.Uncertain, scanUiStateFromContractStatus("uncertain"))
        assertEquals(ScanUiState.Unavailable, scanUiStateFromContractStatus("unavailable"))
        assertEquals(ScanUiState.Error, scanUiStateFromContractStatus("error"))
    }

    @Test fun unknownContractStateIsNeverMappedToSafe() {
        assertNull(scanUiStateFromContractStatus("completed"))
        assertNull(scanUiStateFromContractStatus("unknown"))
    }
}
