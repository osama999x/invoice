import { ApiProperty } from "@nestjs/swagger";
import { IsEmail, IsIn, IsString, MaxLength, MinLength } from "class-validator";
import { AdminRole } from "../../common/admin-token";

export class CreateAdminDto {
  @ApiProperty({ example: "Maria Costa" })
  @IsString()
  @MinLength(2)
  @MaxLength(80)
  name!: string;

  @ApiProperty({ example: "maria@policalco.local" })
  @IsEmail()
  @MaxLength(200)
  email!: string;

  @ApiProperty({ minLength: 8 })
  @IsString()
  @MinLength(8)
  @MaxLength(200)
  password!: string;

  @ApiProperty({ enum: ["owner", "admin"], default: "admin" })
  @IsIn(["owner", "admin"])
  role!: AdminRole;
}
