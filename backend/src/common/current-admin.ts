import { createParamDecorator, ExecutionContext } from "@nestjs/common";
import type { Request } from "express";
import { AdminToken } from "./admin-token";

export const CurrentAdmin = createParamDecorator(
  (_data: unknown, context: ExecutionContext): AdminToken => {
    const request = context.switchToHttp().getRequest<Request & { admin: AdminToken }>();
    return request.admin;
  },
);
