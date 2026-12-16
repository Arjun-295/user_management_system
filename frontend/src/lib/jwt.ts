export function decodeJWT(token: string): unknown {
  try {
    // 1. Split JWT into its three parts
    const parts = token.split(".");

    if (parts.length !== 3) {
      throw new Error("Invalid JWT format");
    }

    // 2. Extract the payload
    const payload = parts[1];

    // 3. Convert Base64URL to Base64
    const base64 = payload
      .replace(/-/g, "+")
      .replace(/_/g, "/");

    // 4. Add required Base64 padding
    const paddedBase64 = base64.padEnd(
      base64.length + (4 - (base64.length % 4)) % 4,
      "="
    );

    // 5. Decode Base64
    const decodedPayload = atob(paddedBase64);

    // 6. Convert JSON string into JavaScript object
    return JSON.parse(decodedPayload) as unknown;

  } catch {
    throw new Error("Unable to decode JWT payload");
  }
}