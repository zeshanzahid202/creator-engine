/**
 * Clean-room Headless Creator Engine SDK.
 * Independently authored REST client wrapper; zero coupling to Hatch platform packages.
 */

import type { BrandConfigContract } from "@creator-engine/shared-contracts";

export interface CreatorEngineClientOptions {
  baseUrl: string;
  accessToken?: string;
}

export class CreatorEngineClient {
  private readonly baseUrl: string;
  private readonly accessToken?: string;

  constructor(options: CreatorEngineClientOptions) {
    this.baseUrl = options.baseUrl.replace(/\/+$/, "");
    this.accessToken = options.accessToken;
  }

  async getHealth(): Promise<Record<string, unknown>> {
    const headers: Record<string, string> = {};
    if (this.accessToken) {
      headers.Authorization = `Bearer ${this.accessToken}`;
    }
    const res = await fetch(`${this.baseUrl}/health`, { headers });
    if (!res.ok) {
      throw new Error(`Health request failed with HTTP ${res.status}`);
    }
    return (await res.json()) as Record<string, unknown>;
  }

  getSdkMetadata(brand?: Partial<BrandConfigContract>): { sdkVersion: string; productName: string } {
    return {
      sdkVersion: "1.0.0",
      productName: brand?.productName || "Creator Engine",
    };
  }
}
