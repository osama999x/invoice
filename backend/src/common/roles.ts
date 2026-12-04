import { SetMetadata } from "@nestjs/common";
import { AdminRole } from "./admin-token";
import { ROLES_KEY } from "./roles.guard";

export const Roles = (...roles: AdminRole[]) => SetMetadata(ROLES_KEY, roles);
