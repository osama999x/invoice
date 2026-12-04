export type AdminRole = "owner" | "admin";

export type AdminToken = {
  sub: string;
  email: string;
  role: AdminRole;
};
