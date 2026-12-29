export type ScanResultStatus = "safe" | "flagged" | "uncertain" | "unavailable" | "error";
export type ScanSource = "web-upload" | "extension-media" | "android-picker";
export type ScanVerdictStatus = "safe" | "flagged" | "uncertain";
export type ScanFailureStatus = "unavailable" | "error";

export interface ScanRequest {
  requestId: string;
  source: ScanSource;
  mimeType: "image/jpeg" | "image/png" | "image/webp";
  bytes: Uint8Array;
}

interface ScanResultBase {
  requestId: string;
  source: ScanSource;
  localOnly: true;
  imageUploaded: false;
  score?: number;
}

export type ScanResult =
  | (ScanResultBase & { status: ScanVerdictStatus; providerId: string; modelVersion: string; reasonCode?: never })
  | (ScanResultBase & { status: ScanFailureStatus; reasonCode: string; providerId?: string; modelVersion?: string });

export const SCAN_RESULT_STATES: readonly ScanResultStatus[];
export const SCAN_STATUSES: readonly ScanResultStatus[];
export const SCAN_VERDICTS: readonly ScanVerdictStatus[];
export const SCAN_SOURCES: readonly ScanSource[];
export const SUPPORTED_IMAGE_TYPES: readonly string[];
export const MAX_IMAGE_BYTES: number;
export const DEFAULT_PREFERENCES: Readonly<{
  protectionEnabled: boolean;
  sensitivity: "low" | "medium" | "high";
  blockStyle: "blur" | "hide";
  clickToReveal: boolean;
  localOnly: true;
}>;
export const SENSITIVITY_LEVELS: readonly ("low" | "medium" | "high")[];
export const BLOCK_STYLES: readonly ("blur" | "hide")[];

export function validateScanRequest(request: unknown): { valid: boolean; reason: string | null };
export function validateScanResult(result: unknown): { valid: boolean; reason: string | null };
export function createUnavailableResult(input: {
  requestId: string; source: ScanSource; reasonCode: string;
}): Extract<ScanResult, { status: "unavailable" }>;
export function createDefaultPreferences(): typeof DEFAULT_PREFERENCES;
export function validatePreferences(value: unknown): { valid: boolean; reason: string | null };
export function normalizeHostRule(input: unknown): string | null;
