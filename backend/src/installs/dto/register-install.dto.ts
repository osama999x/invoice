import { IsString, IsUUID, MaxLength } from "class-validator";

export class RegisterInstallDto {
  @IsUUID()
  installId!: string;

  @IsString()
  @MaxLength(120)
  computerName!: string;

  @IsString()
  @MaxLength(160)
  osVersion!: string;
}
