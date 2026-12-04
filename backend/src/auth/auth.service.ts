import { Injectable, UnauthorizedException } from "@nestjs/common";
import { JwtService } from "@nestjs/jwt";
import { compareSync } from "bcryptjs";
import { AdminsService, toResponse } from "../admins/admins.service";
import { AdminToken } from "../common/admin-token";
import { LoginDto, LoginResponseDto } from "./dto/login.dto";
import { AdminResponseDto } from "../admins/dto/admin-response.dto";

@Injectable()
export class AuthService {
  constructor(
    private readonly jwt: JwtService,
    private readonly admins: AdminsService,
  ) {}

  async login(dto: LoginDto): Promise<LoginResponseDto> {
    const admin = await this.admins.findByEmail(dto.email);
    const passwordMatches = !!admin && compareSync(dto.password, admin.passwordHash);
    if (!admin || !admin.active || !passwordMatches) {
      throw new UnauthorizedException("Email or password is wrong");
    }
    admin.lastLoginAt = new Date();
    await admin.save();
    const token: AdminToken = { sub: admin.id, email: admin.email, role: admin.role };
    return { accessToken: this.jwt.sign(token) };
  }

  async me(token: AdminToken): Promise<AdminResponseDto> {
    const admin = await this.admins.findById(token.sub);
    if (!admin || !admin.active) throw new UnauthorizedException("Sign in required");
    return toResponse(admin);
  }
}
