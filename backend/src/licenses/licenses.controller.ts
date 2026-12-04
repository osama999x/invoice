import { Body, Controller, Get, Param, ParseUUIDPipe, Patch, Post, Req, UseGuards } from "@nestjs/common";
import { ApiBearerAuth, ApiOperation, ApiTags } from "@nestjs/swagger";
import type { Request } from "express";
import { JwtAuthGuard } from "../common/jwt-auth.guard";
import { clientIp } from "../common/client-ip";
import { ConsumeInvoiceDto } from "./dto/consume-invoice.dto";
import { SignedLicenseDto } from "./dto/license-decision.dto";
import { UpdateLicenseDto } from "./dto/update-license.dto";
import { LicensesService } from "./licenses.service";

@ApiTags("licenses")
@Controller("licenses")
export class LicensesController {
  constructor(private readonly licenses: LicensesService) {}

  @Get(":installId/status")
  @ApiOperation({ summary: "Signed decision, without counting an invoice" })
  status(@Param("installId", ParseUUIDPipe) installId: string, @Req() request: Request): Promise<SignedLicenseDto> {
    return this.licenses.status(installId, clientIp(request));
  }

  @Post("consume")
  @ApiOperation({ summary: "Count one invoice when the PC is allowed and still under the limit" })
  consume(@Body() dto: ConsumeInvoiceDto, @Req() request: Request): Promise<SignedLicenseDto> {
    return this.licenses.consume(dto.installId, clientIp(request));
  }

  @Patch(":installId")
  @ApiBearerAuth()
  @ApiOperation({ summary: "Allow, stop, or change the invoice limit" })
  @UseGuards(JwtAuthGuard)
  update(
    @Param("installId", ParseUUIDPipe) installId: string,
    @Body() dto: UpdateLicenseDto,
  ) {
    return this.licenses.update(installId, dto);
  }
}
