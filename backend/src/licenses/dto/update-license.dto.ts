import { IsIn, IsInt, IsOptional, Max, Min } from "class-validator";

export class UpdateLicenseDto {
  @IsOptional()
  @IsIn(["pending", "trial", "allowed", "stopped"])
  status?: "pending" | "trial" | "allowed" | "stopped";

  @IsOptional()
  @IsInt()
  @Min(0)
  @Max(1000000)
  invoiceLimit?: number;
}
