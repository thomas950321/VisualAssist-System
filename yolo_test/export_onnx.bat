@echo off
set MODEL=%~1
if "%MODEL%"=="" set MODEL=yolov8n.pt
echo [匯出 %MODEL% -> ONNX] 供手機 App 使用
echo.
python -c "from ultralytics import YOLO; m=YOLO(r'%MODEL%'); m.export(format='onnx', imgsz=640, dynamic=False, simplify=True)"
echo.
echo [複製到 mobile_app/public/models/yolov8n.onnx]
set ONNX_FILE=%~dpn1.onnx
if "%~1"=="" set ONNX_FILE=yolov8n.onnx
if exist "%ONNX_FILE%" (
    copy /Y "%ONNX_FILE%" "..\mobile_app\public\models\yolov8n.onnx"
    echo 複製完成！
) else (
    echo [ERROR] 找不到 %ONNX_FILE%，匯出可能失敗了。
)
pause

