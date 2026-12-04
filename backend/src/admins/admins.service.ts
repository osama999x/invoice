import {
  ConflictException,
  ForbiddenException,
  Injectable,
  NotFoundException,
  OnModuleInit,
} from "@nestjs/common";
import { ConfigService } from "@nestjs/config";
import { InjectModel } from "@nestjs/mongoose";
import { hashSync } from "bcryptjs";
import { Model, Types } from "mongoose";
import { AdminToken } from "../common/admin-token";
import { Admin, AdminDocument } from "./admin.schema";
import { AdminResponseDto } from "./dto/admin-response.dto";
import { CreateAdminDto } from "./dto/create-admin.dto";
import { UpdateAdminDto } from "./dto/update-admin.dto";

@Injectable()
export class AdminsService implements OnModuleInit {
  constructor(
    @InjectModel(Admin.name) private readonly admins: Model<AdminDocument>,
    private readonly config: ConfigService,
  ) {}

  async onModuleInit() {
    if ((await this.admins.countDocuments()) > 0) return;
    await this.admins.create({
      name: "Owner",
      email: this.config.getOrThrow<string>("ADMIN_EMAIL").toLowerCase(),
      passwordHash: hashSync(this.config.getOrThrow<string>("ADMIN_PASSWORD"), 10),
      role: "owner",
      active: true,
    });
  }

  findByEmail(email: string) {
    return this.admins.findOne({ email: email.trim().toLowerCase() });
  }

  findById(id: string) {
    if (!Types.ObjectId.isValid(id)) return Promise.resolve(null);
    return this.admins.findById(id);
  }

  async list(): Promise<AdminResponseDto[]> {
    const rows = await this.admins.find().sort({ createdAt: 1 }).exec();
    return rows.map(toResponse);
  }

  async create(dto: CreateAdminDto): Promise<AdminResponseDto> {
    const email = dto.email.trim().toLowerCase();
    const existing = await this.admins.findOne({ email });
    if (existing) throw new ConflictException("An admin with this email already exists");
    const created = await this.admins.create({
      name: dto.name.trim(),
      email,
      passwordHash: hashSync(dto.password, 10),
      role: dto.role,
      active: true,
    });
    return toResponse(created);
  }

  async update(actor: AdminToken, id: string, dto: UpdateAdminDto): Promise<AdminResponseDto> {
    const target = await this.findById(id);
    if (!target) throw new NotFoundException("Admin not found");
    const self = actor.sub === target.id;
    if (actor.role !== "owner" && !self) {
      throw new ForbiddenException("You can only change your own account");
    }
    if (actor.role !== "owner" && (dto.role !== undefined || dto.active !== undefined)) {
      throw new ForbiddenException("Only an owner can change role or access");
    }
    if (dto.active === false && self) {
      throw new ForbiddenException("You cannot turn off your own account");
    }
    const removingOwner = target.role === "owner" && (dto.role === "admin" || dto.active === false);
    if (removingOwner && (await this.admins.countDocuments({ role: "owner", active: true })) <= 1) {
      throw new ForbiddenException("Keep at least one active owner");
    }
    if (dto.name) target.name = dto.name.trim();
    if (dto.role) target.role = dto.role;
    if (dto.active !== undefined) target.active = dto.active;
    if (dto.password) target.passwordHash = hashSync(dto.password, 10);
    await target.save();
    return toResponse(target);
  }
}

export function toResponse(row: AdminDocument): AdminResponseDto {
  const createdAt = row.get("createdAt") as Date | undefined;
  return {
    id: row.id,
    name: row.name,
    email: row.email,
    role: row.role,
    active: row.active,
    lastLoginAt: row.lastLoginAt ? row.lastLoginAt.toISOString() : null,
    createdAt: createdAt?.toISOString() || new Date(0).toISOString(),
  };
}
