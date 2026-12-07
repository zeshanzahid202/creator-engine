import type { ActionsModule } from "./index";

type FieldProps = {
  maxLength?: number;
  minLength?: number;
  required?: boolean;
};

export function actionFields<TActions extends ActionsModule>(): {
  [K in keyof TActions]: Record<string, FieldProps>;
} {
  const emptyProps: FieldProps = {};
  const fieldProxy = new Proxy({} as Record<string, FieldProps>, {
    get() {
      return emptyProps;
    },
  });
  return new Proxy({} as { [K in keyof TActions]: Record<string, FieldProps> }, {
    get() {
      return fieldProxy;
    },
  });
}
