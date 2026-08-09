from pathlib import Path
import re

path = Path('index.html')
html = path.read_text(encoding='utf-8')
marker = '<!-- order-improvements-v1 -->'
if marker in html:
    print('Poprawki są już zastosowane.')
    raise SystemExit(0)

def replace_once(source, old, new, label):
    if old not in source:
        raise RuntimeError(f'Nie znaleziono fragmentu: {label}')
    return source.replace(old, new, 1)

html = replace_once(
    html,
    '''              <label class="full">
                Typ zlecenia''',
    '''              <label>
                Ilość zleceń
                <input type="number" id="order-quantity" min="1" max="99" step="1" value="1" inputmode="numeric" />
              </label>
              <label class="full">
                Typ zlecenia''',
    'pole Ilość zleceń'
)

html = replace_once(
    html,
    "      orderLocation: document.getElementById('order-location'),",
    "      orderLocation: document.getElementById('order-location'),\n      orderQuantity: document.getElementById('order-quantity'),",
    'referencja orderQuantity'
)

html = replace_once(
    html,
    "      els.orderLocation.value = order.location || '';\n      setType(order.type);",
    "      els.orderLocation.value = order.location || '';\n      els.orderQuantity.value = 1;\n      setType(order.type);",
    'reset mnożnika podczas edycji'
)

pattern = re.compile(r"    els\.orderForm\.addEventListener\('submit', event => \{.*?\n    \}\);\n\n    els\.list\.addEventListener", re.S)
replacement = '''    els.orderForm.addEventListener('submit', event => {
      event.preventDefault();
      if (!state.selectedDayId) {
        showToast('Najpierw wybierz dzień pracy.');
        return;
      }
      const day = getDayById(state.selectedDayId);
      if (!day) {
        showToast('Wybrany dzień już nie istnieje.');
        return;
      }
      const orderNumber = sanitizeOrder(els.orderNumber.value);
      const location = els.orderLocation.value.trim();
      if (!orderNumber || !location) {
        showToast('Wpisz numer zlecenia i miejscowość.');
        return;
      }
      const quantity = state.editOrderId
        ? 1
        : Math.max(1, Math.min(99, Math.floor(Number(els.orderQuantity.value) || 1)));
      const createOrder = () => ({
        id: crypto.randomUUID(),
        orderNumber,
        location,
        type: state.currentType,
        amount: RATE[state.currentType]
      });
      const editedOrder = state.editOrderId ? { ...createOrder(), id: state.editOrderId } : null;
      state.days = state.days.map(item => {
        if (item.id !== day.id) return item;
        const orders = state.editOrderId
          ? item.orders.map(existing => existing.id === state.editOrderId ? editedOrder : existing)
          : [...item.orders, ...Array.from({ length: quantity }, createOrder)];
        return { ...item, orders };
      });
      saveState();
      showToast(state.editOrderId ? 'Zapisano zlecenie.' : quantity === 1 ? 'Dodano zlecenie.' : `Dodano ${quantity} zleceń.`);
      resetOrderForm();
      renderAll();
      selectDay(day.id, false);
    });

    els.list.addEventListener'''
html, count = pattern.subn(replacement, html, count=1)
if count != 1:
    raise RuntimeError('Nie znaleziono obsługi formularza zlecenia.')

html = html.replace('      selectDay(day.id, true);', '      selectDay(day.id, false);')
html = html.replace('</body>', f'  {marker}\n</body>')
path.write_text(html, encoding='utf-8')
print('Zastosowano poprawki do index.html.')
