import { PageLayout } from '@/components/layout/PageLayout'
import { TextBoxSettings } from '@/components/reader/TextBoxSettings'

export function SettingsPage() {

  return (
    <PageLayout
      left={[
        {
          title: 'Themes',
          content: (
            <div className="space-y-4 text-sm text-muted-foreground">
              <section className="space-y-2">
                <h3 className="text-base font-medium text-primary">── # Saved Themes ──</h3>
              </section>

              <section className="space-y-2">
                <h3 className="text-base font-bold text-primary">── # Preset themes ──</h3>

              </section>
            </div>
          ),
        },
        {
          title: 'Profile',
          content: <p className="text-muted-foreground">User data</p>,
        },
      ]}
    >
      {/* display text box settings component from TextBoxSettings.tsx */}
      <TextBoxSettings />
    </PageLayout>
  )
}
