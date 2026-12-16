"use client";

import { useMemo, useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { decodeJWT } from "@/lib/jwt";
import {
  formatRemainingTime,
  formatTimestamp,
  parseSessionClaims,
} from "@/lib/session";
import { useCurrentTime } from "@/hooks/use-current-time";

export default function SessionInfo() {
  const { accessToken, isLoading } = useAuth();
  const currentTime = useCurrentTime();
  const [isOpen, setIsOpen] = useState(false);

  const { claims, error } = useMemo(() => {
    if (isLoading) {
      return { claims: null, error: null };
    }

    if (!accessToken) {
      return {
        claims: null,
        error: "No active session token is available.",
      };
    }

    try {
      return {
        claims: parseSessionClaims(decodeJWT(accessToken)),
        error: null,
      };
    } catch (cause) {
      return {
        claims: null,
        error:
          cause instanceof Error
            ? cause.message
            : "Unable to read session information.",
      };
    }
  }, [accessToken, isLoading]);

  const sessionContent = isLoading ? (
    <p role="status" className="text-sm text-gray-500">
      Loading session...
    </p>
  ) : error || !claims ? (
    <p role="alert" className="text-sm text-red-600">
      {error ?? "Session information is unavailable."}
    </p>
  ) : (
    <>
      <dl className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div className="min-w-0">
          <dt className="text-sm text-gray-500">Issued at</dt>
          <dd className="font-medium">{formatTimestamp(claims.iat)}</dd>
        </div>

        <div className="min-w-0">
          <dt className="text-sm text-gray-500">Expires at</dt>
          <dd className="font-medium">{formatTimestamp(claims.exp)}</dd>
        </div>

        <div className="min-w-0">
          <dt className="text-sm text-gray-500">Token ID</dt>
          <dd className="break-all font-mono text-sm">{claims.jti}</dd>
        </div>

        <div className="min-w-0">
          <dt className="text-sm text-gray-500">Token type</dt>
          <dd className="font-medium">{claims.token_type}</dd>
        </div>

        <div className="sm:col-span-2">
          <dt className="text-sm text-gray-500">Session status</dt>
          <dd
            aria-live="polite"
            className={
              claims.exp <= currentTime
                ? "font-medium text-red-600"
                : "font-medium text-green-700"
            }
          >
            {claims.exp <= currentTime
              ? "Expired"
              : formatRemainingTime(claims.exp - currentTime)}
          </dd>
        </div>
      </dl>

      <p className="mt-4 text-xs text-gray-500">
        Session details are decoded for display only. The backend verifies
        tokens for authorization.
      </p>
    </>
  );

  return (
    <div className="relative">
      <button
        type="button"
        aria-expanded={isOpen}
        aria-controls="session-info-popover"
        onClick={() => setIsOpen((open) => !open)}
        className="rounded-lg border px-4 py-2 text-sm hover:bg-gray-50"
      >
        Session info
      </button>

      {isOpen && (
        <div
          id="session-info-popover"
          role="region"
          aria-label="Session information"
          className="absolute right-0 top-full z-50 mt-2 w-80 max-w-[calc(100vw-2rem)]"
        >
          <section
            className="rounded-xl border bg-white p-6 shadow-lg"
            aria-busy={isLoading}
          >
            <h2 className="mb-5 text-lg font-semibold">
              Session Information
            </h2>
            {sessionContent}
          </section>
        </div>
      )}
    </div>
  );
}
