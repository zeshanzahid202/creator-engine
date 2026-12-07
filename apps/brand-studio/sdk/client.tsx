import { createElement } from "react";
import { QueryClient } from "@tanstack/react-query";
import type { z } from "zod";
import type { ActionsModule } from "./index";

export const spaceQueryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 5_000,
    },
  },
});

export type ActionClient<TActions extends ActionsModule> = {
  [K in keyof TActions]: (
    args: z.input<TActions[K]["request"]>,
  ) => Promise<z.infer<TActions[K]["response"]>>;
};

export type ApiRequest<
  TClient extends Record<string, (args: any) => Promise<any>>,
  K extends keyof TClient,
> = Parameters<TClient[K]>[0];

export type ApiResponse<
  TClient extends Record<string, (args: any) => Promise<any>>,
  K extends keyof TClient,
> = Awaited<ReturnType<TClient[K]>>;

export function createActionClient<TActions extends ActionsModule>(
  options: { endpoint?: string } = {},
): ActionClient<TActions> {
  const endpoint = options.endpoint ?? "/actions";
  return new Proxy({} as ActionClient<TActions>, {
    get(_target, prop) {
      if (typeof prop !== "string") return undefined;
      return async (args: unknown) => {
        const headers: Record<string, string> = { "content-type": "application/json" };
        if (typeof localStorage !== "undefined") {
          const token = localStorage.getItem("ce_brand_studio_token");
          if (token) headers.authorization = `Bearer ${token}`;
        }
        const res = await fetch(endpoint, {
          method: "POST",
          headers,
          body: JSON.stringify({ action: prop, args: args ?? {} }),
        });
        const payload = (await res.json().catch(() => ({}))) as {
          ok?: boolean;
          result?: unknown;
          error?: string;
          invalidated?: boolean;
        };
        if (!res.ok || payload.ok === false) {
          throw new Error(payload.error || `Action "${prop}" failed (${res.status})`);
        }
        if (payload.invalidated) {
          await spaceQueryClient.invalidateQueries();
        }
        return payload.result;
      };
    },
  });
}

export function SafeAreaTopScrim(props?: { backgroundColor?: string }) {
  return createElement("div", {
    className: "h-safe-top pointer-events-none",
    style: props?.backgroundColor ? { backgroundColor: props.backgroundColor } : undefined,
    "aria-hidden": true,
  });
}

export function bytesToBase64(bytes: Uint8Array): string {
  let binary = "";
  const chunkSize = 0x8000;
  for (let i = 0; i < bytes.length; i += chunkSize) {
    const slice = bytes.subarray(i, i + chunkSize);
    binary += String.fromCharCode(...slice);
  }
  return btoa(binary);
}
