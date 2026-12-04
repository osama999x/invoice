import { Prop, Schema, SchemaFactory } from "@nestjs/mongoose";
import { HydratedDocument } from "mongoose";

export type InstallDocument = HydratedDocument<Install>;

@Schema({ timestamps: true })
export class Install {
  @Prop({ required: true, unique: true, index: true })
  installId!: string;

  @Prop({ required: true, default: "" })
  computerName!: string;

  @Prop({ required: true, default: "" })
  osVersion!: string;

  @Prop({ required: true, default: "" })
  lastIp!: string;

  @Prop({ required: true, enum: ["pending", "trial", "allowed", "stopped"], default: "pending" })
  status!: "pending" | "trial" | "allowed" | "stopped";

  @Prop({ required: true, min: 0, default: 30 })
  invoiceLimit!: number;

  @Prop({ required: true, min: 0, default: 0 })
  usedCount!: number;

  @Prop({ required: true })
  lastSeenAt!: Date;
}

export const InstallSchema = SchemaFactory.createForClass(Install);
