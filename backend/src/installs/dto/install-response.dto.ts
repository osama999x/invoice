export class InstallResponseDto {
  installId!: string;
  computerName!: string;
  osVersion!: string;
  lastIp!: string;
  status!: string;
  invoiceLimit!: number;
  usedCount!: number;
  remaining!: number;
  lastSeenAt!: string;
  createdAt!: string;
}
