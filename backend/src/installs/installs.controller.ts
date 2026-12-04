import { Body, Controller, Get, Post, Req, UseGuards } from "@nestjs/common";
import { ApiBearerAuth, ApiOperation, ApiTags } from "@nestjs/swagger";
import type { Request } from "express";
import { JwtAuthGuard } from "../common/jwt-auth.guard";
import { clientIp } from "../common/client-ip";
import { InstallResponseDto } from "./dto/install-response.dto";
import { RegisterInstallDto } from "./dto/register-install.dto";
import { InstallsService } from "./installs.service";

@ApiTags("installs")
@Controller("installs")
export class InstallsController {
  constructor(private readonly installs: InstallsService) {}

  @Post("register")
  @ApiOperation({ summary: "Desktop app checks in. The first PC becomes a 30-invoice trial." })
  register(@Body() dto: RegisterInstallDto, @Req() request: Request): Promise<InstallResponseDto> {
    return this.installs.register(dto, clientIp(request));
  }

  @Get()
  @ApiBearerAuth()
  @ApiOperation({ summary: "Installed PCs" })
  @UseGuards(JwtAuthGuard)
  list(): Promise<InstallResponseDto[]> {
    return this.installs.list();
  }
}
