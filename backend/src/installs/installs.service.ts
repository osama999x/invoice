import { Injectable } from "@nestjs/common";
import { ConfigService } from "@nestjs/config";
import { InjectModel } from "@nestjs/mongoose";
import { Model } from "mongoose";
import { InstallResponseDto } from "./dto/install-response.dto";
import { RegisterInstallDto } from "./dto/register-install.dto";
import { Install, InstallDocument } from "./install.schema";

@Injectable()
export class InstallsService {
  constructor(
    @InjectModel(Install.name) private readonly installs: Model<InstallDocument>,
    private readonly config: ConfigService,
  ) {}

  async register(dto: RegisterInstallDto, ip: string): Promise<InstallResponseDto> {
    const existing = await this.installs.findOne({ installId: dto.installId });
    if (existing) {
      existing.computerName = dto.computerName;
      existing.osVersion = dto.osVersion;
      existing.lastIp = ip;
      existing.lastSeenAt = new Date();
      await existing.save();
      return toResponse(existing);
    }
    const firstOnly = this.config.get<string>("AUTO_TRIAL_FIRST_ONLY") !== "false";
    const alreadyClaimed = firstOnly && (await this.installs.countDocuments()) > 0;
    const created = await this.installs.create({
      installId: dto.installId,
      computerName: dto.computerName,
      osVersion: dto.osVersion,
      lastIp: ip,
      status: alreadyClaimed ? "pending" : "trial",
      invoiceLimit: 30,
      usedCount: 0,
      lastSeenAt: new Date(),
    });
    return toResponse(created);
  }

  async list(): Promise<InstallResponseDto[]> {
    const rows = await this.installs.find().sort({ createdAt: -1 }).exec();
    return rows.map((row) => toResponse(row));
  }

  async find(installId: string) {
    return this.installs.findOne({ installId });
  }

  claimSlot(installId: string, ip: string) {
    return this.installs.findOneAndUpdate(
      {
        installId,
        status: { $in: ["trial", "allowed"] },
        $expr: { $lt: ["$usedCount", "$invoiceLimit"] },
      },
      { $inc: { usedCount: 1 }, $set: { lastIp: ip, lastSeenAt: new Date() } },
      { new: true },
    );
  }
}

export function toResponse(row: InstallDocument): InstallResponseDto {
  const limit = row.invoiceLimit;
  const remaining = Math.max(0, limit - row.usedCount);
  return {
    installId: row.installId,
    computerName: row.computerName,
    osVersion: row.osVersion,
    lastIp: row.lastIp,
    status: row.status,
    invoiceLimit: limit,
    usedCount: row.usedCount,
    remaining,
    lastSeenAt: row.lastSeenAt.toISOString(),
    createdAt: (row.get("createdAt") as Date | undefined)?.toISOString() || row.lastSeenAt.toISOString(),
  };
}
