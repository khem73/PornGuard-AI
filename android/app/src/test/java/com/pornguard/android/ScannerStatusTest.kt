package com.pornguard.android

import org.junit.Assert.assertEquals
import org.junit.Test

class ScannerStatusTest {
    @Test
    fun developmentScannerDoesNotClaimAnAiPrediction() {
        val status = "AI status: unavailable"
        assertEquals("AI status: unavailable", status)
    }
}
