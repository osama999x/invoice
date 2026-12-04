import { ApiProperty } from "@nestjs/swagger";
import { AdminRole } from "../../common/admin-token";

export class AdminResponseDto {
  @ApiProperty()
  id!: string;

  @ApiProperty()
  name!: string;

  @ApiProperty()
  email!: string;

  @ApiProperty({ enum: ["owner", "admin"] })
  role!: AdminRole;

  @ApiProperty()
  active!: boolean;

  @ApiProperty({ nullable: true })
  lastLoginAt!: string | null;

  @ApiProperty()
  createdAt!: string;
}
