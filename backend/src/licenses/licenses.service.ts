import { Injectable, NotFoundException } from "@nestjs/common";
import { SigningService, type LicensePayload } from "../common/signing.service";
import { InstallDocument } from "../installs/install.schema";
import { InstallsService, toResponse } from "../installs/installs.service";
import { UpdateLicenseDto } from "./dto/update-license.dto";
import { SignedLicenseDto } from "./dto/license-decision.dto";

const ACTIVE = ["trial", "allowed"];

@Injectable()
export class LicensesService {
  constructor(
    private readonly installs: InstallsService,
    private readonly signing: SigningService,
  ) {}

  async status(installId: string, ip: string): Promise<SignedLicenseDto> {
    const row = await this.installs.find(installId);
    if (!row) {
      return this.signing.sign(this.decision(installId, "pending", 30, 0, false, "pending"));
    }
    row.lastIp = ip;
    row.lastSeenAt = new Date();
    await row.save();
    return this.signing.sign(this.fromRow(row));
  }

  async consume(installId: string, ip: string): Promise<SignedLicenseDto> {
    const claimed = await this.installs.claimSlot(installId, ip);
    if (claimed) {
      return this.signing.sign(this.decision(
        claimed.installId,
        claimed.status,
        claimed.invoiceLimit,
        claimed.usedCount,
        true,
        "ok",
      ));
    }
    const row = await this.installs.find(installId);
    if (!row) {
      return this.signing.sign(this.decision(installId, "pending", 30, 0, false, "pending"));
    }
    return this.signing.sign(this.fromRow(row));
  }

  async update(installId: string, dto: UpdateLicenseDto) {
    const row = await this.installs.find(installId);
    if (!row) {
      throw new NotFoundException("This PC is not registered");
    }
    if (dto.status) {
      row.status = dto.status;
    }
    if (dto.invoiceLimit !== undefined) {
      row.invoiceLimit = dto.invoiceLimit;
    }
    row.lastSeenAt = new Date();
    await row.save();
    return toResponse(row);
  }

  private fromRow(row: InstallDocument): LicensePayload {
    const active = ACTIVE.includes(row.status);
    const remaining = Math.max(0, row.invoiceLimit - row.usedCount);
    let reason = "ok";
    if (!active) {
      reason = row.status === "stopped" ? "stopped" : "pending";
    } else if (remaining <= 0) {
      reason = "limit";
    }
    return this.decision(
      row.installId,
      row.status,
      row.invoiceLimit,
      row.usedCount,
      reason === "ok",
      reason,
    );
  }

  private decision(
    installId: string,
    status: string,
    invoiceLimit: number,
    usedCount: number,
    allowed: boolean,
    reason: string,
  ): LicensePayload {
    return {
      installId,
      allowed,
      status,
      invoiceLimit,
      usedCount,
      remaining: Math.max(0, invoiceLimit - usedCount),
      reason,
      exp: Date.now() + 2 * 60 * 1000,
    };
  }
}
