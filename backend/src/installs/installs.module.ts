import { Module } from "@nestjs/common";
import { MongooseModule } from "@nestjs/mongoose";
import { Install, InstallSchema } from "./install.schema";
import { InstallsController } from "./installs.controller";
import { InstallsService } from "./installs.service";

@Module({
  imports: [MongooseModule.forFeature([{ name: Install.name, schema: InstallSchema }])],
  controllers: [InstallsController],
  providers: [InstallsService],
  exports: [InstallsService, MongooseModule],
})
export class InstallsModule {}
