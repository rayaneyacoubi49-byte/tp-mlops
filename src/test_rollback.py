
from mlflow.tracking import MlflowClient

client = MlflowClient(tracking_uri="http://127.0.0.1:5000")
model_name = "fraude"

before = client.get_model_version_by_alias(model_name, "production")
print("Production before rollback:", before.version)

try:
    client.set_registered_model_alias(model_name, "production", "2")
    current = client.get_model_version_by_alias(model_name, "production")
    print("Production after switch:", current.version)

    assert current.version == "2", "Alias did not switch to version 2"

finally:
    client.set_registered_model_alias(model_name, "production", "1")

restored = client.get_model_version_by_alias(model_name, "production")
print("Production restored:", restored.version)

assert restored.version == "1", "Alias was not restored to version 1"
print("ROLLBACK TEST PASSED")
