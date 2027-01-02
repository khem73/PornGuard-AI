package com.pornguard.android

enum class ScannerAvailability(val userMessage: String) {
    MODEL_NOT_BUNDLED("AI status: unavailable"),
    READY("AI status: ready"),
    ERROR("AI status: unavailable because the scanner failed")
}
