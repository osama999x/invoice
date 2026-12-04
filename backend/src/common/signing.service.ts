import { Injectable, OnModuleInit } from "@nestjs/common";
import { ConfigService } from "@nestjs/config";
import { createPrivateKey, sign, type KeyObject } from "crypto";
import { readFileSync } from "fs";
import { join } from "path";

export type LicensePayload = {
  installId: string;
  allowed: boolean;
  status: string;
  invoiceLimit: number;
  usedCount: number;
  remaining: number;
  reason: string;
  exp: number;
};

@Injectable()
export class SigningService implements OnModuleInit {
  private key!: KeyObject;

  constructor(private readonly config: ConfigService) {}

  onModuleInit() {
    const file = this.config.get<string>("LICENSE_PRIVATE_KEY_FILE") || "keys/private.pem";
    const pem = readFileSync(join(process.cwd(), file), "utf8");
    this.key = createPrivateKey(pem);
  }

  sign(payload: LicensePayload) {
    const body = Buffer.from(JSON.stringify(payload));
    const signature = sign(null, body, this.key);
    return {
      payload: body.toString("base64url"),
      signature: signature.toString("base64url"),
    };
  }
}
