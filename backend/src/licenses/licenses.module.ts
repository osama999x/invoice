import { Module } from "@nestjs/common";
import { SigningService } from "../common/signing.service";
import { InstallsModule } from "../installs/installs.module";
import { LicensesController } from "./licenses.controller";
import { LicensesService } from "./licenses.service";

@Module({
  imports: [InstallsModule],
  controllers: [LicensesController],
  providers: [LicensesService, SigningService],
})
export class LicensesModule {}
