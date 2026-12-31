"""实时接触与滑移示例。请按实际相机编号修改 cam_id，启动和标定时保持空载。
白点表示接触中心，橙色箭头表示滑移方向。信号和力曲线可用滚轮缩放。
"""

import cv2
import numpy as np

from xensesdk import ExampleView, Sensor

SHOW_FORCE = False  # 当前型号和推理模式支持 Force6DTuned 时，可改为 True 显示三轴力


def main():
    sensor = Sensor.create(cam_id=0)
    try:
        view = ExampleView(sensor, title="Contact & Slip", show_scene=False)
        image_view = view.create2d(Sensor.OutputType.Rectify)

        contact_plot = view.createPlot("ContactSignal", ["signal"], height=150, y_limits=(-1, 5), wheel_zoom=True)
        slip_plot = view.createPlot("SlipSignal", ["signal"], height=150, y_limits=(-1, 50), wheel_zoom=True)
        area_plot = view.createPlot("ContactArea", ["area"], height=150, y_limits=(0, 1))
        state_plot = view.createPlot("State", ["Contact", "Slip"], height=150, y_limits=(-1.2, 1.2))

        outputs = ["Rectify", "Contact", "Slip", "ContactArea", "ContactCenter", "SlipDirection"]
        outputs += ["ContactSignal", "SlipSignal"]
        if SHOW_FORCE:
            outputs.append("Force6DTuned")
            force_plot = view.createPlot("Force (N)", ["Fx", "Fy", "Fz"], height=150, wheel_zoom=True)

        def update():
            # 一次读取同一帧的结果，返回顺序与 outputs 一致。
            values = sensor.selectSensorInfo(*outputs)
            image, contact, slip, area, center, direction, contact_signal, slip_signal, *force = values
            image = image.copy()
            status = "CONTACT" if contact else "NO CONTACT"
            if slip:
                status = "SLIP"
            cv2.putText(image, f"{status}  {area:.1%}", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            # 无接触区域时中心为 NaN，有效时将归一化坐标换算为像素坐标。
            if np.isfinite(center).all():
                height, width = image.shape[:2]
                point = (center * [width, height]).astype(int)
                if slip:
                    end = (point + 70 * direction).astype(int)
                    cv2.arrowedLine(image, point, end, (6, 119, 217), 4)
                cv2.circle(image, point, 6, (255, 255, 255), -1)

            image_view.setData(Sensor.OutputType.Rectify, image)
            contact_plot.setData([contact_signal])
            slip_plot.setData([slip_signal])
            area_plot.setData([area])
            state_plot.setData([int(contact), -int(slip)])  # 接触向上，滑移向下
            if SHOW_FORCE:
                force_plot.setData(force[0][:3])

        view.setCallback(update)
        view.show()
    finally:
        sensor.release()


if __name__ == "__main__":
    main()
