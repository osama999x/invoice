import { IsUUID } from "class-validator";

export class ConsumeInvoiceDto {
  @IsUUID()
  installId!: string;
}
