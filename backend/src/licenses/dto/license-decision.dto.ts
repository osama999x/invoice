import { ApiProperty } from "@nestjs/swagger";

export class SignedLicenseDto {
  @ApiProperty({ description: "Base64url JSON decision" })
  payload!: string;

  @ApiProperty({ description: "Ed25519 signature of the payload, base64url" })
  signature!: string;
}
