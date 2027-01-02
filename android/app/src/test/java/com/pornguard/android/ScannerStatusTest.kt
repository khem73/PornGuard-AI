package com.pornguard.android

import org.junit.Assert.assertEquals
import org.junit.Test

class ScannerStatusTest {
    @Test
    fun missingModelIsReportedAsUnavailable() {
        assertEquals(
            "AI status: unavailable",
            ScannerAvailability.MODEL_NOT_BUNDLED.userMessage
        )
    }

    @Test
    fun scannerErrorDoesNotLookLikeACompletedPrediction() {
        assertEquals(
            "AI status: unavailable because the scanner failed",
            ScannerAvailability.ERROR.userMessage
        )
    }
}
