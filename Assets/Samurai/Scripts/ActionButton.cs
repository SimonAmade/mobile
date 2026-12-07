using UnityEngine;
using UnityEngine.EventSystems;

namespace Samurai
{
    public class ActionButton : MonoBehaviour, IPointerDownHandler
    {
        public enum Action { Attack, Spin, NextTier }
        public Action action;

        public void OnPointerDown(PointerEventData e)
        {
            var p = PlayerController.Instance;
            if (p == null) return;
            switch (action)
            {
                case Action.Attack: p.RequestAttack(); break;
                case Action.Spin: p.RequestSpin(); break;
                case Action.NextTier: p.NextTier(); break;
            }
        }
    }
}
