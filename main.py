# input: đối tượng chứa thông tin đặt hàng gồm: product_id, quantity
# output: trả về lỗi 201  kèm thông tin đơn hàng và số sản phẩm trong kho phải bị trừ tương ứng
# output thất bại: trả lỗi 400 và 404 kèm thông báo lỗi 

# các bước logic xử lý:
# b1: Nhận product_id và quantity từ Client gửi lên
# b2: kiểm tra số lượng nhập vào nếu lỗi ít hơn 0 thì raise lỗi 400 Bad Request với thông báo "Số lượng mua phải lớn hơn 0"
# b3: tìm xem product_id có tồn tại trong danh sách sản phẩm không, nếu không có thì raise lỗi 404 Not Found với thông báo "Sản phẩm không tồn tại"
# b4: sau khi thấy rồi thì so sánh với số hàng trong kho, nếu số lượng mua lớn hơn số hàng trong kho thì raise lỗi 400 Bad Request với thông báo "Sản phẩm không đủ số lượng trong kho"
# b5: sau khi hợp lệ hết thì thực hiện trừ số lượng trong kho, tính tổng tiền đơn hàng, tạo object đơn hàng đó rồi append vào orders_db
# b6: trả về thông tin đơn hàng vừa tạo cho Client với mã trạng thái 201

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0},
]

orders_db = []

# nhận dữ liệu từ Client gửi lên khi đặt hàng
class OrderCreate(BaseModel):
    product_id: int
    quantity: int


# trả về cho Client khi tạo đơn hàng thành công
class OrderResponse(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    total_price: float

# XỬ LÝ TẠO ĐƠN HÀNG
@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(order_in: OrderCreate):
    # dữ liệu số lượng không hợp lệ
    if order_in.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng mua phải lớn hơn 0",
        )

    # Khởi tạo biến để lưu sản phẩm tìm được
    found_product = None

    # tìm sản phẩm trong danh sách
    for product in products_db:
        if product["id"] == order_in.product_id:
            found_product = product
            break 

    # Nếu chạy hết vòng lặp mà vẫn là None tức là ID sai
    if found_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sản phẩm không tồn tại",
        )

    # dữ liệu vượt quá tồn kho 
    if order_in.quantity > found_product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sản phẩm không đủ số lượng trong kho",
        )

    # Xử lý khi mọi thứ đều ĐÚNG
    # Trừ số lượng hàng trong kho của sản phẩm đó
    found_product["stock"] = found_product["stock"] - order_in.quantity

    # Tính tổng tiền của đơn hàng này
    total_money = found_product["price"] * order_in.quantity

    # Tạo object đơn hàng mới
    new_order = {
        "order_id": len(orders_db) + 1,
        "product_id": order_in.product_id,
        "quantity": order_in.quantity,
        "total_price": total_money,
    }

    # Thêm đơn hàng mới vào danh sách lưu trữ đơn hàng
    orders_db.append(new_order)

    # Trả về kết quả cho phía Client
    return new_order


#xem danh sách sản phẩm sau khi mua
@app.get("/products")
def get_all_products():
    return products_db