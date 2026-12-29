export const MAX_IMAGE_BYTES = 20 * 1024 * 1024;
export const SUPPORTED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"] as const;

export type ImageInputValidation =
  | { valid: true }
  | { valid: false; reason: "unsupported_type" | "empty_file" | "too_large" };

export function validateImageInput(file: { type: string; size: number }): ImageInputValidation {
  if (!SUPPORTED_IMAGE_TYPES.includes(file.type as (typeof SUPPORTED_IMAGE_TYPES)[number])) {
    return { valid: false, reason: "unsupported_type" };
  }
  if (!Number.isFinite(file.size) || file.size < 1) {
    return { valid: false, reason: "empty_file" };
  }
  if (file.size > MAX_IMAGE_BYTES) {
    return { valid: false, reason: "too_large" };
  }
  return { valid: true };
}
