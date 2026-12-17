import { type FormEvent, useState } from "react";
import { api, ApiError, Site, SiteInput } from "./api";
import { useNavigate, Link } from "@tanstack/react-router";
import {
  Alert,
  Button,
  Group,
  NumberInput,
  Stack,
  TextInput,
  Title,
} from "@mantine/core";


//   gebruikt door new en edit
export function SiteFormPage({ site }: { site?: Site }) {

  const navigate = useNavigate();

  const [errors, setErrors] = useState<Record<string, string>>({});
  const [general, setGeneral] = useState("");

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();

    const f = new FormData(e.currentTarget);

    const num = (k: string) => {
      const value = String(f.get(k) ?? "").trim();
      return value === "" ? null : Number(value);
    };

    const body = {
      clientName: String(f.get("clientName")),
      address: String(f.get("address")),
      latitude: num("latitude"),
      longitude: num("longitude"),
      roofAreaM2: num("roofAreaM2"),
      peakKwp: num("peakKwp"),
    } as unknown as SiteInput;

    setErrors({});
    setGeneral("");

    try {
      if (site) await api.updateSite(site.id, body);
      else {
        await api.createSite(body);
      }

      await navigate({to: "/"})
    } catch (err) {
      const a = err as ApiError;

      setErrors(a.fields);
      if (!Object.keys(a.fields).length) {
        setGeneral(a.message);
      }
      }
    }

  return (

      <Stack maw={500} mx="auto" gap="md">
        <Title order={2}>
          {site ? "Edit site" : "Add site"}
        </Title>

        <form onSubmit={submit}>
          <Stack gap="md">
            <TextInput
                label="Client name"
                name="clientName"
                defaultValue={site?.clientName ?? ""}
                error={errors.clientName}
                required
            />

            <TextInput
                label="Address"
                name="address"
                defaultValue={site?.address ?? ""}
                error={errors.address}
                required
            />

            <NumberInput
                label="Latitude"
                name="latitude"
                defaultValue={site?.latitude ?? undefined}
                error={errors.latitude}
                min={-90}
                max={90}
                decimalScale={6}
                required
                hideControls
            />

            <NumberInput
                label="Longitude"
                name="longitude"
                defaultValue={site?.longitude ?? undefined}
                error={errors.longitude}
                min={-180}
                max={180}
                decimalScale={6}
                required
                hideControls
            />

            <NumberInput
                label="Roof area (m², optional)"
                name="roofAreaM2"
                defaultValue={site?.roofAreaM2 ?? undefined}
                error={errors.roofAreaM2}
                min={0}
                decimalScale={2}
                hideControls
            />

            <NumberInput
                label="Panel capacity (kWp)"
                name="peakKwp"
                defaultValue={site?.peakKwp ?? undefined}
                error={errors.peakKwp}
                min={0}
                decimalScale={2}
                required
                hideControls
            />

            {general && (
                <Alert color="red" title="Error">
                  {general}
                </Alert>
            )}

            <Group justify="flex-start">
              <Button type="submit">
                Save site
              </Button>

              <Button
                  component={Link}
                  to="/"
                  variant="default"
              >
                Cancel
              </Button>
            </Group>
          </Stack>
        </form>
      </Stack>

  );
}

