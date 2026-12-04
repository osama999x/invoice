import { ValidationPipe } from "@nestjs/common";
import { ConfigService } from "@nestjs/config";
import { NestFactory } from "@nestjs/core";
import { DocumentBuilder, SwaggerModule } from "@nestjs/swagger";
import { AppModule } from "./app.module";

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  const config = app.get(ConfigService);
  if (config.get<string>("TRUST_PROXY") === "true") {
    app.getHttpAdapter().getInstance().set("trust proxy", 1);
  }
  const configured = config.get<string>("CORS_ORIGIN") || "http://127.0.0.1:3000,http://localhost:3000";
  const origin =
    configured.trim() === "*"
      ? true
      : configured.split(",").map((item) => item.trim()).filter(Boolean);
  app.enableCors({ origin });
  app.useGlobalPipes(
    new ValidationPipe({
      whitelist: true,
      forbidNonWhitelisted: true,
      transform: true,
    }),
  );
  const port = Number(config.get<string>("PORT") || 4000);
  const swagger = new DocumentBuilder()
    .setTitle("POLICALÇO License API")
    .setDescription("Signed license decisions for the desktop app, plus the admin portal.")
    .setVersion("1.0")
    .addBearerAuth()
    .build();
  SwaggerModule.setup("docs", app, SwaggerModule.createDocument(app, swagger));
  await app.listen(port);
}

bootstrap();
