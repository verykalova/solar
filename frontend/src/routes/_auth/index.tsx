import { createFileRoute, useRouter, Link, createLink} from "@tanstack/react-router";
import { useState } from "react";
import { api, Site} from "../../api";
import {
    Alert,
    Button,
    Group,
    Table,
    Text,
    Title,
} from "@mantine/core";

export const Route = createFileRoute("/_auth/")({
    loader: () => api.sites(),
    component: () => <SiteList sites={Route.useLoaderData()} />,
});

const MantineLink = createLink(Button);

function SiteList({ sites }: { sites: Site[] }) {
  const router = useRouter();
  const [error, setError] = useState("");

  async function remove(s: Site) {
    if (!confirm(`Delete ${s.clientName}?`)) return;

    try {
      await api.deleteSite(s.id);
      await router.invalidate();
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (


      <>
          {error && (
              <Alert color="red" title="Error" mb="md">
                  {error}
              </Alert>
          )}

          <Group justify="space-between" mb="lg">
              <Title order={2}>Client sites</Title>

              <Button
                  component={Link}
                  to="/sites/new"
              >
                  Add site
              </Button>
          </Group>

          {sites.length === 0 ? (
              <Text c="dimmed">
                  No sites yet. Add your first client site.
              </Text>
          ) : (
              <Table.ScrollContainer minWidth={600}>
                  <Table striped highlightOnHover withTableBorder>
                      <Table.Thead>
                          <Table.Tr>
                              <Table.Th>Client</Table.Th>
                              <Table.Th>Address</Table.Th>
                              <Table.Th>kWp</Table.Th>
                              <Table.Th>Actions</Table.Th>
                          </Table.Tr>
                      </Table.Thead>

                      <Table.Tbody>
                          {sites.map((s) => (
                              <Table.Tr key={s.id}>
                                  <Table.Td>{s.clientName}</Table.Td>
                                  <Table.Td>{s.address}</Table.Td>
                                  <Table.Td>{s.peakKwp}</Table.Td>
                                  <Table.Td>
                                      <Group gap="xs" wrap="nowrap">
                                          <MantineLink

                                              to="/sites/$siteId"
                                              params={{ siteId: String(s.id) }}
                                              // size="xs"
                                              // variant="light"

                                          >
                                              View
                                          </MantineLink>

                                          <MantineLink

                                              to="/sites/$siteId/edit"
                                              params={{ siteId: String(s.id) }}
                                              // size="xs"
                                              // variant="light"
                                              // color="gray"

                                          >
                                              Edit
                                          </MantineLink>

                                          <Button
                                              size="xs"
                                              color="red"
                                              variant="light"

                                              onClick={() => remove(s)}
                                          >
                                              Delete
                                          </Button>
                                      </Group>
                                  </Table.Td>
                              </Table.Tr>
                          ))}
                      </Table.Tbody>
                  </Table>
              </Table.ScrollContainer>
          )}
      </>


  );
  }