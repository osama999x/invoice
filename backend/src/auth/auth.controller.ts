import { Body, Controller, Get, Post, UseGuards } from "@nestjs/common";
import { ApiBearerAuth, ApiOkResponse, ApiOperation, ApiTags } from "@nestjs/swagger";
import { AdminResponseDto } from "../admins/dto/admin-response.dto";
import { AdminToken } from "../common/admin-token";
import { CurrentAdmin } from "../common/current-admin";
import { JwtAuthGuard } from "../common/jwt-auth.guard";
import { AuthService } from "./auth.service";
import { LoginDto, LoginResponseDto } from "./dto/login.dto";

@ApiTags("auth")
@Controller("auth")
export class AuthController {
  constructor(private readonly auth: AuthService) {}

  @Post("login")
  @ApiOperation({ summary: "Sign in and receive a 12-hour token" })
  @ApiOkResponse({ type: LoginResponseDto })
  login(@Body() dto: LoginDto): Promise<LoginResponseDto> {
    return this.auth.login(dto);
  }

  @Get("me")
  @ApiBearerAuth()
  @UseGuards(JwtAuthGuard)
  @ApiOperation({ summary: "The signed-in admin" })
  @ApiOkResponse({ type: AdminResponseDto })
  me(@CurrentAdmin() admin: AdminToken): Promise<AdminResponseDto> {
    return this.auth.me(admin);
  }
}
