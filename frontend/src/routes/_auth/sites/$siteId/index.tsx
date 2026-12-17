import { useEffect, useState, type FormEvent } from "react";
import { createFileRoute, Link } from "@tanstack/react-router";
import { api, ApiError, type BatteryResult, type Production, type Site } from "../../../../api";
import { Alert, Anchor, Button, Group, Loader, NumberInput, Stack, Table, Text, Title } from "@mantine/core";
import { BarChart } from "@mantine/charts";


const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const nf = (n: number) => n.toLocaleString("en", { maximumFractionDigits: 0 });


export const Route = createFileRoute("/_auth/sites/$siteId/")({
    loader: ({ params }) => api.site(params.siteId),
    component: SiteDetailPage,
});

function SiteDetailPage() {
    const site = Route.useLoaderData();
    return <Detail key={site.id} site={site} />;
}

function Detail({ site }: { site: Site }) {
    const [prod, setProd] = useState<Production | null>(null);
    const [prodErr, setProdErr] = useState("");
    const [bat, setBat] = useState<BatteryResult | null>(null);
    const [batErr, setBatErr] = useState("");

    const [capacity, setCapacity] = useState<string | number>("");
    const [annualUse, setAnnualUse] = useState<string | number>("");

    useEffect(() => { api.production(site.id).then(setProd).catch((e) => setProdErr(e.message)); }, [site.id]);

    async function run(e: FormEvent<HTMLFormElement>) {
        e.preventDefault();
        setBatErr(""); setBat(null);
        try { setBat(await api.battery(site.id, Number(capacity), Number(annualUse))); }
        catch (err) { const a = err as ApiError;
            setBatErr(Object.values(a.fields)[0] ?? a.message); }
    }

    return (
        <Stack gap="md">
            <Anchor component={Link} to="/">Back to sites</Anchor>
            <div>
                <Title order={2}>{site.clientName}</Title>
                <Text c="dimmed">{site.address} · {site.peakKwp} kWp{site.roofAreaM2 ? ` · ${site.roofAreaM2} m²` : ""}</Text>
            </div>

            <Title order={3}>Estimated production (in a typical year) </Title>
            {prodErr && <Alert color="red">{prodErr}</Alert>}
            {!prod && !prodErr && <Loader size="sm" />}
            {prod && (
                <>
                    <Text><b>{nf(prod.yearlyKwh)} kWh</b> per year</Text>
                    <BarChart
                        h={250}
                        data={prod.monthlyKwh.map((m) => ({ month: MONTHS[m.month - 1], kWh: Math.round(m.kwh) }))}
                        dataKey="month"
                        series={[{ name: "kWh", color: "green.6" }]}
                        withBarValueLabel
                    />
                </>
            )}

            <Title order={3}>Self-use with a home battery</Title>
            <form onSubmit={run}>
                <Group align="flex-end">
                    <NumberInput label="Battery capacity (kWh)" value={capacity} onChange={setCapacity} min={0} required hideControls/>
                    <NumberInput label="Household use (kWh/year)" value={annualUse} onChange={setAnnualUse} min={1} required hideControls/>

                    <Button type="submit">Calculate</Button>
                </Group>
            </form>
            {batErr && <Alert color="red">{batErr}</Alert>}
            {bat && (
                <>
                    <Text>Estimated production {nf(bat.productionKwh)} kWh (one reference year: 2023) · consumption {nf(bat.consumptionKwh)} kWh</Text>
                    <Table>
                        <Table.Thead>
                            <Table.Tr><Table.Th /><Table.Th>Without battery</Table.Th><Table.Th>With battery</Table.Th></Table.Tr>
                        </Table.Thead>
                        <Table.Tbody>
                            <Table.Tr>
                                <Table.Td>Solar energy used by the client</Table.Td>
                                <Table.Td>{nf(bat.withoutBattery.selfUsedKwh)} kWh</Table.Td>
                                <Table.Td>{nf(bat.withBattery.selfUsedKwh)} kWh</Table.Td>
                            </Table.Tr>
                        </Table.Tbody>
                    </Table>
                    <Text><b>The battery adds {nf(bat.batteryAddsKwh)} kWh</b> of self-used solar energy per year.</Text>
                </>
            )}
        </Stack>

    );
}
