import { Body, Controller, Get, Param, Patch, Post, UseGuards } from "@nestjs/common";
import { ApiBearerAuth, ApiOkResponse, ApiOperation, ApiTags } from "@nestjs/swagger";
import { AdminToken } from "../common/admin-token";
import { CurrentAdmin } from "../common/current-admin";
import { JwtAuthGuard } from "../common/jwt-auth.guard";
import { Roles } from "../common/roles";
import { RolesGuard } from "../common/roles.guard";
import { AdminsService } from "./admins.service";
import { AdminResponseDto } from "./dto/admin-response.dto";
import { CreateAdminDto } from "./dto/create-admin.dto";
import { UpdateAdminDto } from "./dto/update-admin.dto";

@ApiTags("admins")
@ApiBearerAuth()
@UseGuards(JwtAuthGuard, RolesGuard)
@Controller("admins")
export class AdminsController {
  constructor(private readonly admins: AdminsService) {}

  @Get()
  @ApiOperation({ summary: "List admin accounts" })
  @ApiOkResponse({ type: AdminResponseDto, isArray: true })
  list(): Promise<AdminResponseDto[]> {
    return this.admins.list();
  }

  @Post()
  @Roles("owner")
  @ApiOperation({ summary: "Create an admin. Owners only." })
  @ApiOkResponse({ type: AdminResponseDto })
  create(@Body() dto: CreateAdminDto): Promise<AdminResponseDto> {
    return this.admins.create(dto);
  }

  @Patch(":id")
  @ApiOperation({ summary: "Update an admin. Owners can update anyone. An admin can update only their own name and password." })
  @ApiOkResponse({ type: AdminResponseDto })
  update(
    @CurrentAdmin() actor: AdminToken,
    @Param("id") id: string,
    @Body() dto: UpdateAdminDto,
  ): Promise<AdminResponseDto> {
    return this.admins.update(actor, id, dto);
  }
}
