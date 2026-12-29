export type ScanStatus = "completed" | "unavailable" | "error";
export type ScanVerdict = "safe" | "flagged" | "uncertain";
export interface ValidationResult { valid: boolean; reason: string | null }
export interface Preferences { protectionEnabled: boolean; sensitivity: "low"|"medium"|"high"; blockStyle: "blur"|"hide"; clickToReveal: boolean; localOnly: true }
export function normalizeHostRule(input: string): string | null;
export function createDefaultPreferences(): Preferences;
export function validatePreferences(value: unknown): ValidationResult;
export function validateScanRequest(value: unknown): ValidationResult;
export function validateScanResult(value: unknown): ValidationResult;
export function createUnavailableResult(reasonCode: string): {status:"unavailable";reasonCode:string};
export const MAX_IMAGE_BYTES: number;
export const SUPPORTED_IMAGE_TYPES: readonly string[];
