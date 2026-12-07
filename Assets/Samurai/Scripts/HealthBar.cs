using UnityEngine;
using UnityEngine.UI;

namespace Samurai
{
    public class HealthBar : MonoBehaviour
    {
        public RectTransform fill;
        public Text label;
        float full;

        void Start() { full = fill.sizeDelta.x; }

        void Update()
        {
            var p = PlayerController.Instance;
            if (p == null) return;
            fill.sizeDelta = new Vector2(full * p.Hp / (float)p.maxHp, fill.sizeDelta.y);
            if (label) label.text = p.Hp + " / " + p.maxHp + "   Katana Nv." + p.tier;
        }
    }
}
