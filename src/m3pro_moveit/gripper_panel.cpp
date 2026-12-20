#include <ament_index_cpp/get_package_prefix.hpp>
#include <pluginlib/class_list_macros.hpp>
#include <rviz_common/panel.hpp>

#include <QDoubleSpinBox>
#include <QFormLayout>
#include <QLabel>
#include <QProcess>
#include <QPushButton>

namespace m3pro_moveit
{

class GripperPanel : public rviz_common::Panel
{
public:
  explicit GripperPanel(QWidget *parent = nullptr) : rviz_common::Panel(parent)
  {
    auto *layout = new QFormLayout(this);
    auto *opening = new QDoubleSpinBox(this);
    opening->setRange(0.0, 100.0);
    opening->setDecimals(1);
    opening->setSuffix("%");
    opening->setValue(50.0);
    auto *apply = new QPushButton(tr("Set opening"), this);
    auto *status = new QLabel(this);
    status->setWordWrap(true);
    layout->addRow(tr("Target opening"), opening);
    layout->addRow(apply);
    layout->addRow(status);

    process_.setProcessChannelMode(QProcess::MergedChannels);
    connect(apply, &QPushButton::clicked, this, [this, opening, apply, status]() {
      try {
        const auto executable =
          ament_index_cpp::get_package_prefix("m3pro_gazebo") + "/lib/m3pro_gazebo/manipulate";
        apply->setEnabled(false);
        status->setText(tr("Moving gripper…"));
        process_.start(
          QString::fromStdString(executable), {"aperture", QString::number(opening->value(), 'f', 1)});
      } catch (const ament_index_cpp::PackageNotFoundError &) {
        status->setText(tr("The m3pro_gazebo package is unavailable."));
      }
    });
    connect(&process_, qOverload<int, QProcess::ExitStatus>(&QProcess::finished),
      this, [this, apply, status](int, QProcess::ExitStatus) {
        const auto output = QString::fromLocal8Bit(process_.readAll()).trimmed();
        status->setText(output.isEmpty() ? tr("The gripper command produced no result.") : output);
        apply->setEnabled(true);
      });
    connect(&process_, &QProcess::errorOccurred, this, [this, apply, status](QProcess::ProcessError error) {
      if (error == QProcess::FailedToStart) {
        status->setText(process_.errorString());
        apply->setEnabled(true);
      }
    });
  }

private:
  QProcess process_;
};

}  // namespace m3pro_moveit

PLUGINLIB_EXPORT_CLASS(m3pro_moveit::GripperPanel, rviz_common::Panel)
